"""
串口相关的API路由和WebSocket
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from typing import List
import asyncio
import json
import logging

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.serial_service import get_serial_service

logger = logging.getLogger(__name__)

router = APIRouter()

# 活跃的WebSocket连接列表
active_serial_connections: List[WebSocket] = []

@router.get("/api/serial/ports")
async def list_serial_ports():
    """获取所有可用的串口设备"""
    try:
        serial_service = get_serial_service()
        ports = serial_service.list_available_ports()
        return {
            "success": True,
            "ports": ports,
            "count": len(ports)
        }
    except Exception as e:
        logger.error(f"获取串口列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/serial/connect")
async def connect_serial_port(request: dict):
    """
    连接到指定串口

    Body:
        {
            "port": "/dev/cu.usbserial-0001",
            "baudrate": 115200
        }
    """
    try:
        port = request.get("port")
        baudrate = request.get("baudrate", 115200)

        if not port:
            raise HTTPException(status_code=400, detail="未指定串口")

        serial_service = get_serial_service()
        success = serial_service.connect(port, baudrate)

        if success:
            return {
                "success": True,
                "message": f"已连接到 {port}",
                "port": port,
                "baudrate": baudrate
            }
        else:
            raise HTTPException(status_code=500, detail="连接失败")

    except Exception as e:
        logger.error(f"连接串口失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/serial/disconnect")
async def disconnect_serial_port():
    """断开串口连接"""
    try:
        serial_service = get_serial_service()
        serial_service.disconnect()
        return {
            "success": True,
            "message": "已断开串口连接"
        }
    except Exception as e:
        logger.error(f"断开串口失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/api/serial/status")
async def get_serial_status():
    """获取串口连接状态"""
    try:
        serial_service = get_serial_service()
        return {
            "connected": serial_service.is_connected(),
            "port": serial_service.port_name
        }
    except Exception as e:
        logger.error(f"获取串口状态失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.websocket("/ws/serial")
async def serial_websocket(websocket: WebSocket):
    """
    串口数据WebSocket流
    实时推送传感器数据到前端
    """
    await websocket.accept()
    active_serial_connections.append(websocket)

    logger.info(f"新的串口数据WebSocket连接，当前连接数: {len(active_serial_connections)}")

    serial_service = get_serial_service()
    last_ping_time = asyncio.get_event_loop().time()
    ping_interval = 30  # 每30秒发送一次心跳

    try:
        # 发送欢迎消息
        await websocket.send_json({
            "type": "status",
            "connected": serial_service.is_connected(),
            "port": serial_service.port_name
        })

        # 持续读取并推送数据
        while True:
            current_time = asyncio.get_event_loop().time()

            if serial_service.is_connected():
                # 获取最新数据（非阻塞）
                data = serial_service.get_latest_data(timeout=0.1)

                if data:
                    # 发送数据到前端
                    await websocket.send_json({
                        "type": "data",
                        "payload": data
                    })
                    last_ping_time = current_time
                else:
                    # 没有数据时短暂等待
                    await asyncio.sleep(0.05)
            else:
                # 如果串口未连接，等待一段时间
                await asyncio.sleep(0.5)

                # 发送状态更新
                await websocket.send_json({
                    "type": "status",
                    "connected": False,
                    "port": None
                })
                last_ping_time = current_time

            # 定期发送心跳
            if current_time - last_ping_time >= ping_interval:
                await websocket.send_json({
                    "type": "ping",
                    "timestamp": current_time
                })
                last_ping_time = current_time

    except WebSocketDisconnect:
        if websocket in active_serial_connections:
            active_serial_connections.remove(websocket)
        logger.info(f"串口数据WebSocket连接断开，当前连接数: {len(active_serial_connections)}")
    except Exception as e:
        logger.error(f"串口数据WebSocket错误: {e}")
        if websocket in active_serial_connections:
            active_serial_connections.remove(websocket)
