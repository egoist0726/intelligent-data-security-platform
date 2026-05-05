"""应用配置"""
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    APP_NAME: str = "智能数据安全治理平台"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # 数据库
    DATABASE_URL: str = "sqlite+aiosqlite:///./data_security.db"
    
    # 文件上传
    UPLOAD_DIR: Path = Path(__file__).parent.parent / "uploads"
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS: set = {"pdf", "png", "jpg", "jpeg", "bmp", "tiff"}
    
    # OCR配置
    OCR_LANG: str = "ch"
    OCR_USE_GPU: bool = False
    OCR_DET_LIMIT_SIDE_LEN: int = 960
    
    # LLM配置 (支持Ollama本地或OpenAI兼容API)
    LLM_PROVIDER: str = "ollama"  # ollama / openai
    LLM_MODEL: str = "modelscope.cn/Qwen/Qwen2.5-7B-Instruct-GGUF:latest"
    LLM_BASE_URL: str = "http://localhost:11434/v1"
    LLM_API_KEY: str = "ollama"
    LLM_TEMPERATURE: float = 0.1
    LLM_MAX_TOKENS: int = 2048
    
    # Embedding模型
    EMBEDDING_MODEL: str = "BAAI/bge-small-zh-v1.5"
    
    # 向量数据库
    CHROMA_PERSIST_DIR: str = str(Path(__file__).parent.parent / "chroma_db")
    
    # 敏感信息分级标准 (GB/T 35273-2020)
    SENSITIVITY_LEVELS: dict = {
        "L1": {"name": "公开", "risk": "无", "mask_method": "none"},
        "L2": {"name": "内部", "risk": "低", "mask_method": "partial"},
        "L3": {"name": "敏感", "risk": "中", "mask_method": "replace"},
        "L4": {"name": "机密", "risk": "高", "mask_method": "full_mask"},
    }
    
    class Config:
        env_file = ".env"

settings = Settings()
