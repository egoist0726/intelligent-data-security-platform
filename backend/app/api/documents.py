"""文档管理API"""
import os
import uuid
import aiofiles
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from ..database import get_db
from ..models.document import Document
from ..schemas.document import DocumentOut, DocumentListOut, UploadResponse
from ..config import settings
from ..services.audit_service import audit_service

router = APIRouter(prefix="/api/documents", tags=["文档管理"])

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "bmp", "tiff"}

@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    """上传文档"""
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {ext}，仅支持 {ALLOWED_EXTENSIONS}")
    
    # 保存文件
    upload_dir = settings.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)
    doc_id = str(uuid.uuid4())
    save_name = f"{doc_id}.{ext}"
    save_path = upload_dir / save_name
    
    content = await file.read()
    file_size = len(content)
    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过50MB限制")
    
    async with aiofiles.open(save_path, 'wb') as f:
        await f.write(content)
    
    file_type = "pdf" if ext == "pdf" else "image"
    
    doc = Document(
        id=doc_id,
        filename=file.filename,
        file_path=str(save_path),
        file_type=file_type,
        file_size=file_size
    )
    db.add(doc)
    await db.commit()
    
    await audit_service.log(db, doc_id, "UPLOAD", f"上传文档: {file.filename}")
    
    return UploadResponse(id=doc_id, filename=file.filename, status="pending", message="上传成功，等待扫描")

@router.get("/list", response_model=DocumentListOut)
async def list_documents(skip: int = 0, limit: int = 20, db: AsyncSession = Depends(get_db)):
    """获取文档列表"""
    count_result = await db.execute(select(Document).order_by(desc(Document.created_at)))
    all_docs = list(count_result.scalars().all())
    total = len(all_docs)
    items = all_docs[skip:skip + limit]
    return DocumentListOut(total=total, items=[DocumentOut.model_validate(d) for d in items])

@router.get("/{doc_id}", response_model=DocumentOut)
async def get_document(doc_id: str, db: AsyncSession = Depends(get_db)):
    """获取单个文档信息"""
    result = await db.execute(select(Document).where(Document.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    return DocumentOut.model_validate(doc)

@router.delete("/{doc_id}")
async def delete_document(doc_id: str, db: AsyncSession = Depends(get_db)):
    """删除文档"""
    result = await db.execute(select(Document).where(Document.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    # 删除文件
    try:
        os.remove(doc.file_path)
    except:
        pass
    await db.delete(doc)
    await db.commit()
    await audit_service.log(db, doc_id, "DELETE", f"删除文档: {doc.filename}")
    return {"message": "删除成功"}
