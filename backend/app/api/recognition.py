"""敏感信息识别API - 核心扫描流水线"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..database import get_db
from ..models.document import Document, ScanResult
from ..schemas.recognition import RecognitionResult, SensitiveItem, TextBlock, ScanRequest
from ..services.ocr_service import ocr_service
from ..services.llm_service import llm_service
from ..services.knowledge_service import knowledge_service
from ..services.masking_service import masking_service
from ..services.audit_service import audit_service
from loguru import logger

router = APIRouter(prefix="/api/recognition", tags=["敏感识别"])

@router.post("/scan", response_model=RecognitionResult)
async def scan_document(req: ScanRequest, db: AsyncSession = Depends(get_db)):
    """扫描文档：执行OCR + LLM识别 + 知识库辅助 + 分级脱敏全流程"""
    result = await db.execute(select(Document).where(Document.id == req.document_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    doc.status = "processing"
    await db.commit()
    
    try:
        logger.info("开始OCR解析: {}".format(doc.filename))
        ocr_result = ocr_service.process_document(doc.file_path)
        
        all_blocks = []
        for page in ocr_result["pages"]:
            for block in page["text_blocks"]:
                all_blocks.append({
                    "block_index": block["block_index"],
                    "text": block["text"],
                    "position": block.get("position", {}),
                    "ocr_confidence": block.get("ocr_confidence"),
                    "page_num": page["page_num"]
                })
        
        if not all_blocks:
            doc.status = "completed"
            doc.overall_level = "L1"
            await db.commit()
            await audit_service.log(db, doc.id, "SCAN", "扫描完成，未检测到文本内容")
            return RecognitionResult(
                document_id=doc.id, filename=doc.filename,
                page_count=ocr_result["page_count"], overall_level="L1",
                text_blocks=[], sensitive_items=[], summary={"message": "未检测到文本"}
            )
        
        sample_text = " ".join([b["text"] for b in all_blocks[:5]])
        knowledge_hints = knowledge_service.search(sample_text, top_k=3)
        hints_text = None
        if knowledge_hints:
            hints_text = "\n".join([
                "- {}: {} (标准等级: {})".format(h['type'], h['rule'], h['level'])
                for h in knowledge_hints
            ])
        
        logger.info("LLM开始分析 {} 个文本块".format(len(all_blocks)))
        llm_result = llm_service.analyze_sensitive_info(all_blocks, hints_text)
        
        findings = llm_result.get("findings", [])
        # Normalize LLM output - fill missing fields
        for i, finding in enumerate(findings):
            if "block_index" not in finding:
                finding["block_index"] = i
            if "is_sensitive" not in finding:
                finding["is_sensitive"] = bool(finding.get("sensitive_type"))
            if "risk_score" not in finding:
                scores = {"L4": 90, "L3": 70, "L2": 40, "L1": 0}
                finding["risk_score"] = scores.get(finding.get("sensitive_level", "L1"), 0)
            if "reasoning" not in finding:
                finding["reasoning"] = "LLM判定"
        # 双引擎: 规则引擎为主 + LLM为辅助
        # 如果LLM返回空结果，直接用规则引擎
        regex_result = llm_service._fallback_result(all_blocks)
        regex_findings = regex_result.get("findings", [])
        if not findings:
            findings = regex_findings
        else:
            for k, llm_f in enumerate(findings):
                bi = llm_f.get("block_index", k)
                rf = regex_findings[bi] if bi < len(regex_findings) else None
                if rf and rf.get("is_sensitive"):
                    if not llm_f.get("is_sensitive"):
                        llm_f["is_sensitive"] = True
                        llm_f["sensitive_type"] = rf["sensitive_type"]
                        llm_f["sensitive_level"] = rf["sensitive_level"]
                        llm_f["risk_score"] = rf["risk_score"]
                        llm_f["reasoning"] = rf.get("reasoning", "规则复核")
        masked_findings = masking_service.apply_masking(findings)
        
        max_level = llm_result.get("summary", {}).get("max_level", "L1")
        level_order = {"L1": 0, "L2": 1, "L3": 2, "L4": 3}
        for f in masked_findings:
            lv = f.get("sensitive_level", "L1")
            if level_order.get(lv, 0) > level_order.get(max_level, 0):
                max_level = lv
        
        saved_items = []
        for finding in masked_findings:
            bi = finding.get("block_index", 0)
            orig_block = all_blocks[bi] if bi < len(all_blocks) else None
            scan_record = ScanResult(
                document_id=doc.id,
                page_num=orig_block["page_num"] if orig_block else 1,
                block_index=bi,
                text_content=finding.get("text", ""),
                position=orig_block["position"] if orig_block else None,
                ocr_confidence=orig_block["ocr_confidence"] if orig_block else None,
                sensitive_type=finding.get("sensitive_type"),
                sensitive_level=finding.get("sensitive_level", "L1"),
                risk_score=finding.get("risk_score", 0),
                mask_method=finding.get("mask_method"),
                masked_text=finding.get("masked_text"),
                reasoning=finding.get("reasoning")
            )
            db.add(scan_record)
            if finding.get("is_sensitive"):
                saved_items.append(SensitiveItem(
                    block_index=bi,
                    text=finding.get("text", ""),
                    sensitive_type=finding.get("sensitive_type", "未知"),
                    sensitive_level=finding.get("sensitive_level", "L1"),
                    risk_score=finding.get("risk_score", 0),
                    mask_method=finding.get("mask_method", "none"),
                    masked_text=finding.get("masked_text"),
                    reasoning=finding.get("reasoning", ""),
                    position=orig_block["position"] if orig_block else None
                ))
        
        doc.status = "completed"
        doc.overall_level = max_level
        await db.commit()
        
        sensitive_count = len(saved_items)
        await audit_service.log(
            db, doc.id, "SCAN",
            "扫描完成: {}页, {}个文本块, 发现{}处敏感信息, 最高等级{}".format(
                ocr_result['page_count'], len(all_blocks), sensitive_count, max_level
            )
        )
        
        text_blocks_out = [
            TextBlock(
                block_index=b["block_index"],
                text=b["text"],
                position=b.get("position"),
                ocr_confidence=b.get("ocr_confidence")
            ) for b in all_blocks
        ]
        
        return RecognitionResult(
            document_id=doc.id,
            filename=doc.filename,
            page_count=ocr_result["page_count"],
            overall_level=max_level,
            text_blocks=text_blocks_out,
            sensitive_items=saved_items,
            summary={
                "total_blocks": len(all_blocks),
                "sensitive_count": sensitive_count,
                "max_level": max_level,
                "level_distribution": {
                    lv: sum(1 for s in saved_items if s.sensitive_level == lv)
                    for lv in ["L1", "L2", "L3", "L4"]
                }
            }
        )
    
    except Exception as e:
        logger.error("扫描失败: {}".format(e))
        doc.status = "failed"
        await db.commit()
        raise HTTPException(status_code=500, detail="扫描失败: {}".format(str(e)))

@router.get("/results/{doc_id}")
async def get_scan_results(doc_id: str, db: AsyncSession = Depends(get_db)):
    """获取文档的扫描结果"""
    result = await db.execute(
        select(ScanResult).where(ScanResult.document_id == doc_id).order_by(ScanResult.page_num, ScanResult.block_index)
    )
    records = list(result.scalars().all())
    return {
        "document_id": doc_id,
        "total": len(records),
        "items": [
            {
                "id": r.id,
                "page_num": r.page_num,
                "block_index": r.block_index,
                "text": r.text_content,
                "sensitive_type": r.sensitive_type,
                "sensitive_level": r.sensitive_level,
                "risk_score": r.risk_score,
                "mask_method": r.mask_method,
                "masked_text": r.masked_text,
                "reasoning": r.reasoning
            } for r in records
        ]
    }
