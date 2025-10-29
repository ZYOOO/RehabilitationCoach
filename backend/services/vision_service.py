"""
七牛云Doubao Vision AI服务
用于康复训练动作分析
"""
import os
import base64
import requests
import logging
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv
from pathlib import Path

# 加载项目根目录的.env文件
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(env_path, override=True)

logger = logging.getLogger(__name__)

class VisionService:
    """AI视觉分析服务"""

    def __init__(self):
        # API配置 - 使用七牛云AI分析服务
        self.base_url = os.getenv("AI_ANALYSIS_BASE_URL", "") + "/chat/completions"
        self.api_key = os.getenv("AI_ANALYSIS_API_KEY", "")
        self.model = "doubao-1.5-vision-pro"
        self.enabled = os.getenv("AI_ANALYSIS_ENABLED", "true").lower() == "true"

        if not self.api_key or not os.getenv("AI_ANALYSIS_BASE_URL"):
            logger.warning("⚠️  AI Vision服务未配置")
            self.enabled = False
        else:
            logger.info(f"✅ AI Vision服务已启用: {self.model}")

    def analyze_rehabilitation_training(
        self,
        user_images: List[str],
        demo_images: List[str],
        exercise_name: str = "康复训练"
    ) -> Optional[Dict[str, Any]]:
        """
        分析用户康复训练动作与示范视频的对比

        Args:
            user_images: 用户动作截图路径列表
            demo_images: 示范视频截图路径列表
            exercise_name: 训练项目名称

        Returns:
            分析结果包含改进建议
        """
        if not self.enabled:
            logger.warning("AI Vision服务未启用")
            return {
                "success": False,
                "error": "AI服务未配置"
            }

        try:
            logger.info("=" * 80)
            logger.info(f"🏋️ 开始康复训练AI分析")
            logger.info(f"   训练项目: {exercise_name}")
            logger.info(f"   用户动作: {len(user_images)} 张")
            logger.info(f"   示范动作: {len(demo_images)} 张")

            # 构建prompt
            prompt = f"""你是一位专业的康复理疗师，请分析用户的{exercise_name}训练动作，并与标准示范动作进行对比。

**分析任务：**
1. 对比用户动作与示范动作的姿态差异
2. 识别用户动作中的问题和不规范之处
3. 评估动作完成质量（0-100分）
4. 提供具体的改进建议

**示范动作图片（标准动作）：**
接下来的{len(demo_images)}张图片是标准示范动作的关键帧。

**用户动作图片：**
后续的{len(user_images)}张图片是用户实际执行的动作。

**请按以下JSON格式输出分析结果：**
{{
    "score": 85,
    "overall_assessment": "整体动作完成较好，但存在一些小问题",
    "problems": [
        "问题1的描述",
        "问题2的描述"
    ],
    "suggestions": [
        "改进建议1",
        "改进建议2"
    ],
    "key_points": [
        "需要注意的要点1",
        "需要注意的要点2"
    ]
}}

请客观、专业地分析，给出实用的康复指导建议。"""

            # 构建消息内容
            content = [{"type": "text", "text": prompt}]

            # 添加示范动作图片
            for idx, img_path in enumerate(demo_images[:5], 1):  # 最多5张示范
                try:
                    with open(img_path, 'rb') as f:
                        image_data = f.read()
                        image_base64 = base64.b64encode(image_data).decode('utf-8')
                        content.append({
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        })
                        logger.info(f"   ✓ 示范图片 {idx}: {os.path.basename(img_path)}")
                except Exception as e:
                    logger.warning(f"   ✗ 示范图片 {idx} 加载失败: {e}")

            # 添加用户动作图片
            for idx, img_path in enumerate(user_images[:10], 1):  # 最多10张用户动作
                try:
                    with open(img_path, 'rb') as f:
                        image_data = f.read()
                        image_base64 = base64.b64encode(image_data).decode('utf-8')
                        content.append({
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        })
                        logger.info(f"   ✓ 用户图片 {idx}: {os.path.basename(img_path)}")
                except Exception as e:
                    logger.warning(f"   ✗ 用户图片 {idx} 加载失败: {e}")

            # 构建API请求
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "stream": False,
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a professional rehabilitation therapist. Analyze exercises and provide guidance in Chinese."
                    },
                    {
                        "role": "user",
                        "content": content
                    }
                ]
            }

            logger.info(f"\n🚀 发送AI分析请求")

            # 发送请求
            import time
            start_time = time.time()
            response = requests.post(self.base_url, json=payload, headers=headers, timeout=60)
            elapsed_time = time.time() - start_time

            logger.info(f"   响应时间: {elapsed_time:.2f}秒")
            logger.info(f"   状态码: {response.status_code}")

            response.raise_for_status()
            result = response.json()

            # 提取回复内容
            if 'choices' in result and len(result['choices']) > 0:
                ai_response = result['choices'][0]['message']['content']

                logger.info(f"\n✅ AI分析完成")
                logger.info(f"   回复内容: {ai_response[:200]}...")
                logger.info("=" * 80)

                # 尝试解析JSON
                import json
                try:
                    analysis = json.loads(ai_response)
                    return {
                        "success": True,
                        "analysis": analysis,
                        "raw_response": ai_response,
                        "usage": result.get('usage', {})
                    }
                except json.JSONDecodeError:
                    # 如果不是JSON，返回原始文本
                    return {
                        "success": True,
                        "analysis": {
                            "overall_assessment": ai_response,
                            "score": None
                        },
                        "raw_response": ai_response,
                        "usage": result.get('usage', {})
                    }
            else:
                logger.error("❌ API响应格式异常")
                return {
                    "success": False,
                    "error": "API响应格式异常"
                }

        except requests.exceptions.RequestException as e:
            logger.error(f"❌ API请求失败: {e}")
            return {
                "success": False,
                "error": f"API请求失败: {str(e)}"
            }
        except Exception as e:
            logger.error(f"❌ 分析异常: {e}")
            return {
                "success": False,
                "error": f"分析异常: {str(e)}"
            }

    def test_connection(self) -> bool:
        """测试API连接"""
        if not self.enabled or not self.api_key:
            return False

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "stream": False,
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": "Hello"
                    }
                ]
            }

            response = requests.post(self.base_url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()

            logger.info("✅ AI Vision API连接成功")
            return True

        except Exception as e:
            logger.error(f"❌ AI Vision API连接失败: {e}")
            return False


# 全局实例
vision_service = VisionService()
