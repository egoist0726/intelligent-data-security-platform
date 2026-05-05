"""审计日志API"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from ..services.audit_service import audit_service
from ..schemas.audit import AuditLogOut, AuditListOut

router = APIRouter(prefix="/api/audit", tags=["审计日志"])

@router.get("/logs", response_model=AuditListOut)
async def get_audit_logs(
    skip: int = Query(0), limit: int = Query(50),
    document_id: str = Query(None), action: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    logs = await audit_service.get_logs(db, skip, limit, document_id, action)
    total = await audit_service.get_log_count(db, document_id)
    return AuditListOut(
        total=total,
        items=[AuditLogOut.model_validate(log) for log in logs]
    )
