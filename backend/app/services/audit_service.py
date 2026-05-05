"""审计日志服务"""
from datetime import datetime
from typing import Optional, List, Dict
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger
from ..models.document import AuditLog, Document, ScanResult

class AuditService:
    """审计日志记录与查询"""
    
    async def log(self, db: AsyncSession, document_id: str, action: str, 
                  detail: str = None, operator: str = "system", ip: str = None):
        """记录审计日志"""
        log = AuditLog(
            document_id=document_id,
            action=action,
            detail=detail,
            operator=operator,
            ip_address=ip
        )
        db.add(log)
        await db.commit()
        logger.info(f"审计日志: {action} | 文档: {document_id}")
    
    async def get_logs(self, db: AsyncSession, skip: int = 0, limit: int = 50,
                       document_id: str = None, action: str = None) -> List[AuditLog]:
        """查询审计日志"""
        query = select(AuditLog).order_by(desc(AuditLog.created_at))
        if document_id:
            query = query.where(AuditLog.document_id == document_id)
        if action:
            query = query.where(AuditLog.action == action)
        query = query.offset(skip).limit(limit)
        result = await db.execute(query)
        return list(result.scalars().all())
    
    async def get_dashboard_stats(self, db: AsyncSession) -> Dict:
        """获取仪表盘统计数据"""
        # 总文档数
        doc_count_result = await db.execute(select(func.count(Document.id)))
        total_docs = doc_count_result.scalar()
        
        # 扫描统计
        scan_result = await db.execute(select(func.count(ScanResult.id)))
        total_scans = scan_result.scalar()
        
        # 等级分布
        level_dist = {"L1": 0, "L2": 0, "L3": 0, "L4": 0}
        for lv in ["L1", "L2", "L3", "L4"]:
            r = await db.execute(
                select(func.count(ScanResult.id)).where(ScanResult.sensitive_level == lv)
            )
            level_dist[lv] = r.scalar() or 0
        
        # 敏感类型分布
        type_result = await db.execute(
            select(ScanResult.sensitive_type, func.count(ScanResult.id))
            .where(ScanResult.sensitive_type != None)
            .group_by(ScanResult.sensitive_type)
        )
        type_dist = {row[0]: row[1] for row in type_result.all()}
        
        # 最近扫描
        recent_result = await db.execute(
            select(Document).order_by(desc(Document.created_at)).limit(10)
        )
        recent = []
        for doc in recent_result.scalars().all():
            recent.append({
                "id": doc.id,
                "filename": doc.filename,
                "status": doc.status,
                "overall_level": doc.overall_level,
                "created_at": doc.created_at.isoformat()
            })
        
        return {
            "total_documents": total_docs,
            "total_scans": total_scans,
            "level_distribution": level_dist,
            "sensitive_type_distribution": type_dist,
            "recent_scans": recent,
            "risk_trend": []
        }
    
    async def get_log_count(self, db: AsyncSession, document_id: str = None) -> int:
        """获取日志总数"""
        query = select(func.count(AuditLog.id))
        if document_id:
            query = query.where(AuditLog.document_id == document_id)
        result = await db.execute(query)
        return result.scalar() or 0

audit_service = AuditService()
