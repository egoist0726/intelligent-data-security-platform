"""仪表盘API"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from ..services.audit_service import audit_service
from ..schemas.audit import DashboardStats

router = APIRouter(prefix="/api/dashboard", tags=["仪表盘"])

@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    return await audit_service.get_dashboard_stats(db)
