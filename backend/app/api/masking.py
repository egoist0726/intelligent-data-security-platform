"""脱敏处理API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..database import get_db
from ..models.document import Document, ScanResult
from ..schemas.recognition import MaskRequest
from ..services.masking_service import masking_service
from ..services.audit_service import audit_service
from loguru import logger

router = APIRouter(prefix="/api/masking", tags=["脱敏处理"])

@router.post("/apply")
async def apply_masking(req: MaskRequest, db: AsyncSession = Depends(get_db)):
    """应用脱敏到文档"""
    result = await db.execute(select(Document).where(Document.id == req.document_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    # 获取扫描结果
    scan_result = await db.execute(
        select(ScanResult).where(ScanResult.document_id == req.document_id)
        .order_by(ScanResult.page_num, ScanResult.block_index)
    )
    records = list(scan_result.scalars().all())
    
    if not records:
        raise HTTPException(status_code=400, detail="请先扫描文档")
    
    # 按页面组织
    pages = {}
    for r in records:
        pn = r.page_num
        if pn not in pages:
            pages[pn] = {"page_num": pn, "text_blocks": []}
        pages[pn]["text_blocks"].append({
            "block_index": r.block_index,
            "text": r.text_content,
            "position": r.position,
            "sensitive_type": r.sensitive_type,
            "sensitive_level": r.sensitive_level,
            "risk_score": r.risk_score,
            "mask_method": r.mask_method,
            "masked_text": r.masked_text
        })
    
    rendered = masking_service.render_masked_document(
        list(pages.values()),
        [{
            "block_index": r.block_index,
            "text": r.text_content,
            "sensitive_type": r.sensitive_type,
            "sensitive_level": r.sensitive_level,
            "risk_score": r.risk_score,
            "mask_method": r.mask_method,
            "masked_text": r.masked_text
        } for r in records]
    )
    
    await audit_service.log(db, doc.id, "MASK", f"脱敏处理完成，{len(records)}个文本块")
    
    return {
        "document_id": doc.id,
        "filename": doc.filename,
        "overall_level": doc.overall_level,
        "pages": rendered
    }
