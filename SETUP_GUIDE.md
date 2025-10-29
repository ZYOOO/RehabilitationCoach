# 项目设置指南

## 当前状态

项目骨架已经创建完成，包含：

### ✅ 已完成的部分
1. **后端结构**
   - FastAPI主入口文件 (`backend/main.py`)
   - MediaPipe视频处理器 (`backend/video_processor.py`)
   - WebSocket视频流路由 (`backend/routes/video_ws.py`)
   - 依赖配置文件 (`backend/requirements.txt`)

2. **前端结构**
   - React + TypeScript + Vite 配置
   - WebSocket视频流接收组件 (`frontend/src/App.tsx`)
   - 响应式UI界面
   - 连接状态监控

3. **配置文件**
   - 启动脚本 (`start_backend.sh`, `start_frontend.sh`)
   - Git忽略配置 (`.gitignore`)
   - 完整的README文档

### 🔄 进行中
- 后端Python依赖安装（MediaPipe较大，正在下载）

## 安装步骤

### 1. 后端依赖安装

```bash
cd backend

# 方法1: 使用系统pip（推荐使用Anaconda的pip）
/opt/anaconda3/bin/pip install -r requirements.txt

# 方法2: 如果已在conda环境中
pip install -r requirements.txt
```

### 2. 前端依赖安装

```bash
cd frontend
npm install
```

## 启动项目

### 启动后端（两个终端）

终端1 - 后端服务：
```bash
cd backend
python main.py
```

终端2 - 前端服务：
```bash
cd frontend
npm run dev
```

或使用提供的启动脚本：
```bash
# 终端1
./start_backend.sh

# 终端2
./start_frontend.sh
```

## 访问应用

- 前端界面: http://localhost:5173
- 后端API文档: http://localhost:8000/docs
- WebSocket接口: ws://localhost:8000/ws/video

## 功能说明

### 核心功能
1. **实时视频流**: 通过WebSocket传输摄像头视频
2. **MediaPipe姿态识别**: 实时检测和绘制人体骨架关键点
3. **连接状态监控**: 显示连接状态和自动重连
4. **响应式UI**: 现代化的用户界面设计

### 技术特点
- 使用FastAPI异步处理视频流
- MediaPipe实现高效姿态识别
- WebSocket实现低延迟视频传输
- React + TypeScript构建类型安全的前端

## 下一步开发计划

根据需求文档，可以继续开发：
1. 康复动作识别算法
2. 动作质量评估
3. 训练计划制定
4. 数据统计和分析
5. 用户管理系统

## 故障排除

### 问题1: 摄像头无法打开
- 检查摄像头是否被其他应用占用
- 确认系统已授予摄像头权限
- macOS用户需要在系统偏好设置中授予终端摄像头权限

### 问题2: MediaPipe安装失败
- 确保使用Python 3.10+
- 使用正确的pip（与python版本匹配）
- 可能需要安装C++编译器（Xcode Command Line Tools）

### 问题3: WebSocket连接失败
- 确认后端服务已启动
- 检查端口8000是否被占用
- 查看浏览器控制台的错误信息

## 项目结构

```
RehabilitationCoach/
├── backend/
│   ├── main.py                 # FastAPI主入口
│   ├── video_processor.py      # MediaPipe视频处理
│   ├── routes/
│   │   ├── __init__.py
│   │   └── video_ws.py         # WebSocket路由
│   └── requirements.txt        # Python依赖
├── frontend/
│   ├── src/
│   │   ├── App.tsx            # 主应用组件
│   │   ├── App.css            # 样式
│   │   ├── main.tsx           # 入口
│   │   └── index.css          # 全局样式
│   ├── index.html             # HTML模板
│   ├── package.json           # Node依赖
│   └── vite.config.ts         # Vite配置
├── start_backend.sh           # 后端启动脚本
├── start_frontend.sh          # 前端启动脚本
├── README.md                  # 主文档
├── SETUP_GUIDE.md            # 本文件
└── .gitignore                # Git配置
```

## 联系方式

如有问题，请查看代码注释或参考HemiplegiaAssistance项目的实现。
