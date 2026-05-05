"""审计相关Pydantic模型"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class AuditLogOut(BaseModel):
    id: str
    document_id: Optional[str]
    action: str
    detail: Optional[str]
    operator: str
    ip_address: Optional[str]
    created_at: datetime
    model_config = {"from_attributes": True}

class AuditListOut(BaseModel):
    total: int
    items: List[AuditLogOut]

class DashboardStats(BaseModel):
    total_documents: int
    total_scans: int
    level_distribution: dict  # {"L1": 10, "L2": 5, ...}
    sensitive_type_distribution: dict
    recent_scans: List[dict]
    risk_trend: List[dict]
