"""文档模型"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, Text, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base

def gen_uuid():
    return str(uuid.uuid4())

class Document(Base):
    __tablename__ = "documents"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(20), nullable=False)
    file_size = Column(Integer)
    page_count = Column(Integer, default=1)
    status = Column(String(20), default="pending")
    overall_level = Column(String(10), nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    scan_results = relationship("ScanResult", back_populates="document", cascade="all, delete-orphan")

class ScanResult(Base):
    __tablename__ = "scan_results"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    document_id = Column(String(36), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    page_num = Column(Integer, nullable=False)
    block_index = Column(Integer, default=0, comment="文本块序号")
    text_content = Column(Text)
    position = Column(JSON)
    ocr_confidence = Column(Float)
    sensitive_type = Column(String(50), nullable=True)
    sensitive_level = Column(String(10), nullable=True)
    risk_score = Column(Float, nullable=True)
    mask_method = Column(String(50), nullable=True)
    masked_text = Column(Text, nullable=True)
    reasoning = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    document = relationship("Document", back_populates="scan_results")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    document_id = Column(String(36), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(50), nullable=False)
    detail = Column(Text)
    operator = Column(String(100), default="system")
    ip_address = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.now)
