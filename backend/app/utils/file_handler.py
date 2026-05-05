"""文件处理工具"""
import os
import hashlib
from pathlib import Path
from typing import Optional
import fitz  # PyMuPDF
from PIL import Image
from ..config import settings

def get_file_hash(file_path: str) -> str:
    """计算文件SHA256"""
    sha = hashlib.sha256()
    with open(file_path, 'rb') as f:
        while chunk := f.read(8192):
            sha.update(chunk)
    return sha.hexdigest()

def pdf_page_count(file_path: str) -> int:
    """获取PDF页数"""
    try:
        doc = fitz.open(file_path)
        count = len(doc)
        doc.close()
        return count
    except:
        return 1

def get_image_info(file_path: str) -> dict:
    """获取图片信息"""
    try:
        img = Image.open(file_path)
        return {"width": img.width, "height": img.height, "format": img.format}
    except:
        return {}

def allowed_file(filename: str) -> bool:
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    return ext in settings.ALLOWED_EXTENSIONS

def ensure_upload_dir():
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
