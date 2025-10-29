#!/bin/bash

echo "正在启动AI康复私教前端应用..."

# 进入前端目录
cd "$(dirname "$0")/frontend"

# 检查node_modules是否存在
if [ ! -d "node_modules" ]; then
    echo "📦 安装依赖..."
    npm install
fi

# 启动开发服务器
echo "✅ 启动前端服务 (http://localhost:5173)"
npm run dev
