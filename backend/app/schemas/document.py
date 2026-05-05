"""文档相关Pydantic模型"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

class DocumentOut(BaseModel):
    id: str
    filename: str
    file_type: str
    file_size: Optional[int] = None
    page_count: int = 1
    status: str
    overall_level: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    model_config = {"from_attributes": True}

class DocumentListOut(BaseModel):
    total: int
    items: List[DocumentOut]

class UploadResponse(BaseModel):
    id: str
    filename: str
    status: str
    message: str
