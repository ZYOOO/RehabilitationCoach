"""
串口服务模块
用于读取ESP32接收器的传感器数据
"""
import serial
import serial.tools.list_ports
import json
import logging
import threading
import time
from typing import Optional, List, Callable, Dict, Any
import queue

logger = logging.getLogger(__name__)

class SerialService:
    """串口服务类"""

    def __init__(self):
        self.serial_port: Optional[serial.Serial] = None
        self.port_name: Optional[str] = None
        self.is_running = False
        self.read_thread: Optional[threading.Thread] = None
        self.data_callbacks: List[Callable[[Dict[str, Any]], None]] = []
        self.data_queue = queue.Queue(maxsize=1000)

    @staticmethod
    def list_available_ports() -> List[Dict[str, str]]:
        """列出所有可用的串口"""
        ports = []
        for port in serial.tools.list_ports.comports():
            ports.append({
                "device": port.device,
                "description": port.description,
                "manufacturer": port.manufacturer or "Unknown"
            })
        logger.info(f"发现 {len(ports)} 个串口设备")
        return ports

    def connect(self, port_name: str, baudrate: int = 115200) -> bool:
        """
        连接到指定串口

        Args:
            port_name: 串口名称（如 /dev/cu.usbserial-0001）
            baudrate: 波特率（默认115200，与ESP32代码一致）

        Returns:
            是否连接成功
        """
        try:
            if self.is_connected():
                logger.warning(f"串口 {self.port_name} 已连接，先断开")
                self.disconnect()

            self.serial_port = serial.Serial(
                port=port_name,
                baudrate=baudrate,
                timeout=1
            )
            self.port_name = port_name
            self.is_running = True

            # 启动读取线程
            self.read_thread = threading.Thread(target=self._read_loop, daemon=True)
            self.read_thread.start()

            logger.info(f"✓ 已连接到串口: {port_name} @ {baudrate} baud")
            return True

        except Exception as e:
            logger.error(f"✗ 连接串口失败: {e}")
            self.serial_port = None
            self.port_name = None
            return False

    def disconnect(self):
        """断开串口连接"""
        self.is_running = False

        if self.read_thread and self.read_thread.is_alive():
            self.read_thread.join(timeout=2)

        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()
            logger.info(f"✓ 已断开串口: {self.port_name}")

        self.serial_port = None
        self.port_name = None

    def is_connected(self) -> bool:
        """检查是否已连接"""
        return self.serial_port is not None and self.serial_port.is_open

    def _read_loop(self):
        """串口读取循环（在后台线程运行）"""
        logger.info("串口读取线程已启动")

        while self.is_running and self.serial_port and self.serial_port.is_open:
            try:
                if self.serial_port.in_waiting > 0:
                    # 读取一行数据
                    line = self.serial_port.readline().decode('utf-8', errors='ignore').strip()

                    if not line:
                        continue

                    # 尝试解析JSON
                    try:
                        data = json.loads(line)

                        # 过滤掉警告消息
                        if data.get("type") == "warn":
                            logger.warning(f"ESP32警告: {data}")
                            continue

                        # 验证数据格式
                        if "dev" in data and "seq" in data:
                            # 添加接收时间戳
                            data["recv_time"] = time.time()

                            # 放入队列
                            try:
                                self.data_queue.put_nowait(data)
                            except queue.Full:
                                logger.warning("数据队列已满，丢弃旧数据")
                                try:
                                    self.data_queue.get_nowait()  # 移除最旧的数据
                                    self.data_queue.put_nowait(data)
                                except:
                                    pass

                            # 调用所有回调函数
                            for callback in self.data_callbacks:
                                try:
                                    callback(data)
                                except Exception as e:
                                    logger.error(f"回调函数执行失败: {e}")

                    except json.JSONDecodeError:
                        # 非JSON数据（如启动信息）
                        logger.debug(f"串口原始数据: {line}")

                else:
                    time.sleep(0.01)  # 避免CPU占用过高

            except Exception as e:
                logger.error(f"读取串口数据出错: {e}")
                time.sleep(0.1)

        logger.info("串口读取线程已结束")

    def register_callback(self, callback: Callable[[Dict[str, Any]], None]):
        """注册数据回调函数"""
        if callback not in self.data_callbacks:
            self.data_callbacks.append(callback)
            logger.info(f"已注册数据回调函数，当前共 {len(self.data_callbacks)} 个")

    def unregister_callback(self, callback: Callable[[Dict[str, Any]], None]):
        """注销数据回调函数"""
        if callback in self.data_callbacks:
            self.data_callbacks.remove(callback)
            logger.info(f"已注销数据回调函数，当前共 {len(self.data_callbacks)} 个")

    def get_latest_data(self, timeout: float = 0.1) -> Optional[Dict[str, Any]]:
        """获取最新数据（阻塞）"""
        try:
            return self.data_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def __del__(self):
        """析构函数"""
        self.disconnect()


# 全局串口服务实例
_serial_service: Optional[SerialService] = None

def get_serial_service() -> SerialService:
    """获取全局串口服务实例"""
    global _serial_service
    if _serial_service is None:
        _serial_service = SerialService()
    return _serial_service
