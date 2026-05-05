"""FastAPI应用入口 - 智能数据安全治理平台"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from loguru import logger
from .config import settings
from .database import init_db
from .utils.file_handler import ensure_upload_dir
from .api import documents, recognition, masking, audit, dashboard

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期"""
    logger.info(f"{settings.APP_NAME} v{settings.APP_VERSION} 启动中...")
    ensure_upload_dir()
    await init_db()
    logger.info("数据库已初始化")
    yield
    logger.info("应用关闭")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(documents.router)
app.include_router(recognition.router)
app.include_router(masking.router)
app.include_router(audit.router)
app.include_router(dashboard.router)

@app.get("/api/health")
async def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "version": settings.APP_VERSION}
