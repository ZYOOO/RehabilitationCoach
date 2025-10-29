"""
FastAPI 主入口文件
腰椎间盘突出症康复辅助系统
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

# 导入路由模块
from routes.video_ws import router as video_ws_router
from routes.serial_routes import router as serial_router
from routes.rehabilitation_routes import router as rehabilitation_router

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("正在启动AI康复私教系统...")

    try:
        yield
    except Exception as e:
        logger.error(f"应用启动失败: {e}")
        raise
    finally:
        logger.info("正在关闭系统...")

# 创建FastAPI应用实例
app = FastAPI(
    title="AI康复私教 - 腰椎间盘突出症康复辅助系统",
    description="通过摄像头识别姿态，辅助腰椎间盘突出症患者进行康复训练",
    version="1.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该限制为特定域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(video_ws_router, prefix="/ws", tags=["video"])
app.include_router(serial_router, tags=["serial"])
app.include_router(rehabilitation_router, tags=["rehabilitation"])

@app.get("/")
async def root():
    """根路径返回系统信息"""
    return {
        "message": "AI康复私教 - 腰椎间盘突出症康复辅助系统",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "api": "/docs",
            "websocket": "/ws/video"
        }
    }

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "message": "系统运行正常"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
