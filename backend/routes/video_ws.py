"""
WebSocket视频流路由
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import asyncio
import json
import logging
from typing import List

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from video_processor import VideoProcessor

logger = logging.getLogger(__name__)

router = APIRouter()

# 全局视频处理器实例
video_processor: VideoProcessor = None
active_connections: List[WebSocket] = []

def get_video_processor():
    """获取或创建视频处理器"""
    global video_processor
    if video_processor is None:
        video_processor = VideoProcessor()
        video_processor.start_processing()
        logger.info("视频处理器已启动")
    return video_processor

@router.websocket("/video")
async def video_websocket(websocket: WebSocket):
    """处理视频流WebSocket连接"""
    await websocket.accept()
    active_connections.append(websocket)

    logger.info(f"新的WebSocket连接，当前连接数: {len(active_connections)}")

    # 获取视频处理器
    processor = get_video_processor()

    last_ping_time = asyncio.get_event_loop().time()
    ping_interval = 30  # 每30秒发送一次心跳
    frame_count = 0

    try:
        while True:
            current_time = asyncio.get_event_loop().time()

            # 获取最新帧（base64编码）
            frame_base64 = processor.get_latest_frame_base64()

            if frame_base64:
                # 发送帧数据到前端
                await websocket.send_json({
                    "type": "frame",
                    "data": frame_base64
                })
                frame_count += 1

                # 视频帧本身就是心跳，更新时间
                if frame_count % 30 == 0:  # 每30帧记录一次
                    last_ping_time = current_time

            # 定期发送心跳（当长时间没有视频帧时）
            if current_time - last_ping_time >= ping_interval:
                await websocket.send_json({
                    "type": "ping",
                    "timestamp": current_time
                })
                last_ping_time = current_time

            # 控制发送帧率（约30fps）
            await asyncio.sleep(0.033)

    except WebSocketDisconnect:
        if websocket in active_connections:
            active_connections.remove(websocket)
        logger.info(f"WebSocket连接断开，当前连接数: {len(active_connections)}")
    except Exception as e:
        logger.error(f"WebSocket错误: {e}")
        if websocket in active_connections:
            active_connections.remove(websocket)
