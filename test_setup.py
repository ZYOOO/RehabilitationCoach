#!/usr/bin/env python
"""
测试脚本：验证所有依赖是否正确安装
"""

import sys

print("=" * 60)
print("检查Python环境和依赖...")
print("=" * 60)

# 检查Python版本
print(f"\n✓ Python版本: {sys.version}")

# 检查依赖
dependencies = [
    ("fastapi", "FastAPI Web框架"),
    ("uvicorn", "ASGI服务器"),
    ("cv2", "OpenCV (计算机视觉)"),
    ("mediapipe", "MediaPipe (姿态识别)"),
    ("numpy", "NumPy (数值计算)"),
    ("websockets", "WebSocket支持"),
]

missing_deps = []
installed_deps = []

for module_name, description in dependencies:
    try:
        if module_name == "cv2":
            import cv2
            version = cv2.__version__
        elif module_name == "mediapipe":
            import mediapipe as mp
            version = mp.__version__
        elif module_name == "fastapi":
            import fastapi
            version = fastapi.__version__
        elif module_name == "uvicorn":
            import uvicorn
            version = uvicorn.__version__
        elif module_name == "numpy":
            import numpy as np
            version = np.__version__
        elif module_name == "websockets":
            import websockets
            version = websockets.__version__

        print(f"✓ {description:30s} ({module_name:15s}) v{version}")
        installed_deps.append(module_name)
    except ImportError as e:
        print(f"✗ {description:30s} ({module_name:15s}) 未安装")
        missing_deps.append(module_name)

print("\n" + "=" * 60)
print("检查结果:")
print("=" * 60)
print(f"✓ 已安装: {len(installed_deps)}/{len(dependencies)}")
print(f"✗ 缺失:   {len(missing_deps)}/{len(dependencies)}")

if missing_deps:
    print(f"\n⚠️  缺失的依赖: {', '.join(missing_deps)}")
    print("\n请运行以下命令安装依赖:")
    print("  cd backend")
    print("  /opt/anaconda3/bin/pip install -r requirements.txt")
    sys.exit(1)
else:
    print("\n🎉 所有依赖已正确安装！")
    print("\n下一步:")
    print("  1. 启动后端: ./start_backend.sh")
    print("  2. 启动前端: ./start_frontend.sh")
    print("  3. 访问: http://localhost:5173")
    sys.exit(0)
