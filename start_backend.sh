#!/bin/bash

echo "正在启动AI康复私教后端服务..."

# 进入后端目录
cd "$(dirname "$0")/backend"

# 检查是否在conda环境中
if [ -z "$CONDA_DEFAULT_ENV" ]; then
    echo "⚠️  警告: 未检测到conda环境"
    echo "建议运行: conda activate hemiplegia"
    read -p "是否继续? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 检查依赖是否安装
echo "检查依赖..."
python -c "import fastapi" 2>/dev/null || {
    echo "❌ 未安装fastapi，正在安装依赖..."
    pip install -r requirements.txt
}

# 启动服务
echo "✅ 启动后端服务 (http://localhost:8000)"
python main.py
