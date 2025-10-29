"""
康复训练API路由
提供康复训练视频播放、动作分析等功能
"""
import os
import asyncio
import base64
import cv2
import logging
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import FileResponse, StreamingResponse
from typing import List, Optional
from pydantic import BaseModel
import json
from pathlib import Path

# 导入服务
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.vision_service import vision_service

logger = logging.getLogger(__name__)
router = APIRouter()

# 配置
VIDEO_PATH = Path(__file__).parent.parent.parent / "video.mp4"
SCREENSHOTS_DIR = Path(__file__).parent.parent / "screenshots"
SCREENSHOTS_DIR.mkdir(exist_ok=True)

class TrainingAnalysisRequest(BaseModel):
    """训练分析请求"""
    user_images: List[str]  # 用户动作图片的base64列表
    demo_frame_times: List[float]  # 示范视频对应时间点列表
    exercise_name: str = "腰椎康复训练"

@router.get("/api/rehabilitation/video")
async def get_training_video():
    """获取康复训练示范视频"""
    if not VIDEO_PATH.exists():
        raise HTTPException(status_code=404, detail="训练视频不存在")

    return FileResponse(
        path=str(VIDEO_PATH),
        media_type="video/mp4",
        filename="training_video.mp4"
    )

@router.get("/api/rehabilitation/video/info")
async def get_video_info():
    """获取视频信息（时长、帧率等）"""
    if not VIDEO_PATH.exists():
        raise HTTPException(status_code=404, detail="训练视频不存在")

    try:
        cap = cv2.VideoCapture(str(VIDEO_PATH))
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps if fps > 0 else 0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        cap.release()

        return {
            "success": True,
            "duration": duration,
            "fps": fps,
            "frame_count": frame_count,
            "width": width,
            "height": height,
            "path": "video.mp4"
        }
    except Exception as e:
        logger.error(f"获取视频信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/rehabilitation/extract_frames")
async def extract_demo_frames(times: List[float]):
    """
    从示范视频中提取指定时间点的帧

    Args:
        times: 时间点列表（秒）

    Returns:
        提取的帧图片路径列表
    """
    if not VIDEO_PATH.exists():
        raise HTTPException(status_code=404, detail="训练视频不存在")

    try:
        cap = cv2.VideoCapture(str(VIDEO_PATH))
        fps = cap.get(cv2.CAP_PROP_FPS)

        extracted_paths = []

        for idx, time_sec in enumerate(times):
            frame_number = int(time_sec * fps)
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)

            ret, frame = cap.read()
            if ret:
                filename = f"demo_frame_{idx}_{time_sec:.2f}s.jpg"
                filepath = SCREENSHOTS_DIR / filename
                cv2.imwrite(str(filepath), frame)
                extracted_paths.append(str(filepath))
                logger.info(f"提取示范帧: {filename}")

        cap.release()

        return {
            "success": True,
            "count": len(extracted_paths),
            "paths": extracted_paths
        }

    except Exception as e:
        logger.error(f"提取视频帧失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/rehabilitation/analyze")
async def analyze_training(request: TrainingAnalysisRequest):
    """
    分析用户训练动作并给出改进建议

    Args:
        request: 包含用户动作图片和示范视频时间点

    Returns:
        AI分析结果和改进建议
    """
    try:
        logger.info(f"收到训练分析请求: {request.exercise_name}")
        logger.info(f"用户图片数: {len(request.user_images)}")
        logger.info(f"示范时间点数: {len(request.demo_frame_times)}")

        # 1. 保存用户动作图片
        user_paths = []
        for idx, img_base64 in enumerate(request.user_images):
            try:
                # 解码base64
                img_data = base64.b64decode(img_base64)
                filename = f"user_action_{idx}.jpg"
                filepath = SCREENSHOTS_DIR / filename

                with open(filepath, 'wb') as f:
                    f.write(img_data)

                user_paths.append(str(filepath))
            except Exception as e:
                logger.warning(f"保存用户图片{idx}失败: {e}")

        if not user_paths:
            raise HTTPException(status_code=400, detail="没有有效的用户图片")

        # 2. 提取示范视频帧
        demo_paths = []
        if VIDEO_PATH.exists() and request.demo_frame_times:
            cap = cv2.VideoCapture(str(VIDEO_PATH))
            fps = cap.get(cv2.CAP_PROP_FPS)

            for idx, time_sec in enumerate(request.demo_frame_times[:5]):  # 最多5帧
                frame_number = int(time_sec * fps)
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)

                ret, frame = cap.read()
                if ret:
                    filename = f"demo_compare_{idx}.jpg"
                    filepath = SCREENSHOTS_DIR / filename
                    cv2.imwrite(str(filepath), frame)
                    demo_paths.append(str(filepath))

            cap.release()

        # 3. 调用AI分析服务
        result = vision_service.analyze_rehabilitation_training(
            user_images=user_paths,
            demo_images=demo_paths,
            exercise_name=request.exercise_name
        )

        if not result or not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error", "AI分析失败"))

        return {
            "success": True,
            "exercise_name": request.exercise_name,
            "analysis": result.get("analysis", {}),
            "user_image_count": len(user_paths),
            "demo_image_count": len(demo_paths),
            "usage": result.get("usage", {})
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"训练分析失败: {e}")
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")

@router.get("/api/rehabilitation/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "video_exists": VIDEO_PATH.exists(),
        "ai_service_enabled": vision_service.enabled
    }
