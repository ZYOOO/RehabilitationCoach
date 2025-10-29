"""
视频处理器主模块
使用OpenCV和MediaPipe进行实时姿态识别
"""
import cv2
import mediapipe as mp
import numpy as np
import threading
import time
import base64
from typing import Optional, Callable
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoProcessor:
    """视频处理核心类"""
    def __init__(self):
        self.capture = None
        self.running = False

        # MediaPipe组件初始化
        self._init_mediapipe()

        # 视频设置
        self.frame_width = 640
        self.frame_height = 480
        self.video_source = 0  # 默认摄像头

        # 最新帧数据
        self.latest_frame = None
        self.frame_lock = threading.Lock()

        logger.info("VideoProcessor初始化完成")

    def _init_mediapipe(self):
        """初始化MediaPipe组件"""
        try:
            # 初始化姿态检测
            self.mp_pose = mp.solutions.pose
            self.pose = self.mp_pose.Pose(
                static_image_mode=False,
                model_complexity=1,
                enable_segmentation=False,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )

            # 初始化绘制工具
            self.mp_drawing = mp.solutions.drawing_utils
            self.mp_drawing_styles = mp.solutions.drawing_styles

            logger.info("MediaPipe初始化成功")
        except Exception as e:
            logger.error(f"MediaPipe初始化失败: {e}")
            raise

    def start_processing(self):
        """开始处理视频流"""
        if self.running:
            logger.warning("视频处理已经在运行")
            return

        try:
            # 打开摄像头
            self.capture = cv2.VideoCapture(self.video_source)
            self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)

            if not self.capture.isOpened():
                raise Exception("无法打开摄像头")

            self.running = True
            self.processing_thread = threading.Thread(target=self._process_loop, daemon=True)
            self.processing_thread.start()

            logger.info("视频处理已启动")
        except Exception as e:
            logger.error(f"启动视频处理失败: {e}")
            raise

    def _process_loop(self):
        """视频处理主循环"""
        while self.running:
            try:
                ret, frame = self.capture.read()
                if not ret:
                    logger.warning("无法读取摄像头帧")
                    time.sleep(0.1)
                    continue

                # 处理帧
                processed_frame = self._process_frame(frame)

                # 更新最新帧
                with self.frame_lock:
                    self.latest_frame = processed_frame

                # 控制帧率
                time.sleep(0.033)  # 约30fps

            except Exception as e:
                logger.error(f"处理帧时出错: {e}")
                time.sleep(0.1)

    def _process_frame(self, frame):
        """处理单个帧"""
        try:
            # 转换颜色空间 BGR -> RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # 姿态检测
            results = self.pose.process(rgb_frame)

            # 绘制姿态骨架
            if results.pose_landmarks:
                self.mp_drawing.draw_landmarks(
                    frame,
                    results.pose_landmarks,
                    self.mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
                )

            return frame

        except Exception as e:
            logger.error(f"处理帧失败: {e}")
            return frame

    def get_latest_frame(self):
        """获取最新处理的帧（原始numpy数组）"""
        with self.frame_lock:
            return self.latest_frame.copy() if self.latest_frame is not None else None

    def get_latest_frame_base64(self):
        """获取最新处理的帧（base64编码）"""
        frame = self.get_latest_frame()
        if frame is None:
            return None

        try:
            # 编码为JPEG
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            # 转换为base64
            frame_base64 = base64.b64encode(buffer).decode('utf-8')
            return frame_base64
        except Exception as e:
            logger.error(f"编码帧失败: {e}")
            return None

    def stop_processing(self):
        """停止处理视频流"""
        self.running = False
        if self.capture:
            self.capture.release()
        logger.info("视频处理已停止")

    def __del__(self):
        """析构函数"""
        self.stop_processing()
