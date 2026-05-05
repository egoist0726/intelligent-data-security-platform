"""识别结果相关Pydantic模型"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

class TextBlock(BaseModel):
    block_index: int
    text: str
    position: Optional[dict] = None  # {x, y, w, h}
    ocr_confidence: Optional[float] = None

class SensitiveItem(BaseModel):
    id: Optional[str] = None
    block_index: int
    text: str
    sensitive_type: str
    sensitive_level: str  # L1-L4
    risk_score: float
    mask_method: str
    masked_text: Optional[str] = None
    reasoning: str
    position: Optional[dict] = None

class RecognitionResult(BaseModel):
    document_id: str
    filename: str
    page_count: int
    overall_level: str
    text_blocks: List[TextBlock] = []
    sensitive_items: List[SensitiveItem] = []
    summary: dict = {}  # 统计信息

class ScanRequest(BaseModel):
    document_id: str

class MaskRequest(BaseModel):
    document_id: str
    mask_rules: Optional[dict] = None  # 自定义脱敏规则覆盖
