# AI康复私教 - 腰椎间盘突出症康复辅助系统

基于MediaPipe姿态识别技术的智能康复训练辅助系统，通过摄像头实时监测用户的康复训练姿态。

## 技术栈

### 后端
- Python 3.10+
- FastAPI - 现代化的Web框架
- OpenCV - 视频处理
- MediaPipe - 姿态识别
- WebSocket - 实时通信

### 前端
- React 18
- TypeScript
- Vite - 构建工具
- WebSocket - 实时视频流接收

## 项目结构

```
RehabilitationCoach/
├── backend/                 # 后端服务
│   ├── main.py             # FastAPI主入口
│   ├── video_processor.py  # 视频处理和MediaPipe集成
│   ├── routes/             # API路由
│   │   └── video_ws.py     # WebSocket视频流路由
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── App.tsx        # 主应用组件
│   │   ├── App.css        # 样式
│   │   └── main.tsx       # 入口文件
│   ├── package.json       # Node依赖
│   └── vite.config.ts     # Vite配置
└── README.md
```

## 快速开始

### 1. 后端设置

```bash
# 进入后端目录
cd backend

# 使用conda环境（推荐复用hemiplegia环境）
conda activate hemiplegia

# 安装依赖
pip install -r requirements.txt

# 启动后端服务
python main.py
```

后端服务将在 `http://localhost:8000` 启动

### 2. 前端设置

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端应用将在 `http://localhost:5173` 启动

## 功能特性

### 当前实现
- ✅ 实时视频流传输（WebSocket）
- ✅ MediaPipe姿态识别
- ✅ 骨架关键点可视化
- ✅ 连接状态监控
- ✅ 自动重连机制

### 计划功能
- 🔄 康复动作识别与评估
- 🔄 训练计划定制
- 🔄 动作纠正提示
- 🔄 训练数据统计
- 🔄 进度追踪

## 开发说明

### 后端API文档

启动后端后，访问以下地址查看API文档：
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### WebSocket接口

```
ws://localhost:8000/ws/video
```

消息格式：
```json
{
  "type": "frame",
  "data": "base64编码的JPEG图像"
}
```

## 系统要求

- Python 3.10 或更高版本
- Node.js 18 或更高版本
- 摄像头设备
- 至少4GB RAM

## 常见问题

### 1. 摄像头无法打开

确保：
- 摄像头已正确连接
- 其他应用没有占用摄像头
- 系统授予了摄像头访问权限

### 2. WebSocket连接失败

检查：
- 后端服务是否正常运行
- 端口8000是否被占用
- 防火墙设置

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交Issue。
