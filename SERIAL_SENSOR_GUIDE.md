# 串口传感器数据采集使用指南

## 📡 功能概述

本系统现已集成ESP32串口数据采集功能，可以实时读取两个可穿戴设备的传感器数据：
- **设备1和设备2**: 分别采集肌电信号(EMG)、加速度(ACC)和电池电压(BATT)数据
- **实时图表**: 使用Recharts库实时绘制三个传感器数据曲线
- **串口管理**: 支持串口列表查看、连接和断开

## 🔌 硬件连接

### 1. ESP32接收器设置

你的ESP32接收器代码配置：
```cpp
Serial.begin(115200);  // 波特率115200
```

数据格式：
```json
{"dev":1,"seq":123,"tx_ms":12345,"emg":1.234,"batt":3.85,"acc":0.05,"from_mac":"XX:XX:XX:XX:XX:XX"}
{"dev":2,"seq":124,"tx_ms":12395,"emg":2.345,"batt":3.92,"acc":0.12,"from_mac":"XX:XX:XX:XX:XX:XX"}
```

### 2. 连接步骤

1. **连接ESP32到电脑**
   - 使用USB线连接ESP32接收器到电脑
   - macOS上会出现类似 `/dev/cu.usbserial-xxxx` 的串口
   - Linux上会出现类似 `/dev/ttyUSB0` 的串口
   - Windows上会出现类似 `COM3` 的串口

2. **授予串口权限** (macOS)
   ```bash
   # 查看串口权限
   ls -l /dev/cu.*

   # 如需要，添加当前用户到dialout组
   sudo dscl . -append /Groups/_dialout GroupMembership $(whoami)
   ```

## 🚀 使用流程

### 1. 启动后端服务

```bash
cd backend
# 安装串口依赖
pip install pyserial

# 启动服务
python main.py
```

后端会启动两个WebSocket服务：
- `ws://localhost:8000/ws/video` - 视频流
- `ws://localhost:8000/ws/serial` - 串口数据流

### 2. 启动前端应用

```bash
cd frontend
# 安装图表库依赖
npm install

# 启动前端
npm run dev
```

访问: http://localhost:5173

### 3. 连接串口

1. 点击页面右上角的 **"⚙️ 串口设置"** 按钮
2. 在弹出的对话框中点击 **"🔄 刷新"** 获取可用串口列表
3. 点击你的ESP32串口设备进行连接
4. 连接成功后，串口状态指示器会变为绿色

### 4. 查看实时数据

1. 点击顶部的 **"📊 传感器数据"** 标签页
2. 查看三个实时图表：
   - **肌电信号(sEMG)**: 显示两个设备的EMG值
   - **线性加速度(m/s²)**: 显示两个设备的加速度
   - **电池电压(V)**: 显示两个设备的电池状态

## 📊 数据说明

### 数据字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `dev` | number | 设备ID (1或2) |
| `seq` | number | 数据包序号 |
| `tx_ms` | number | 发送时间戳(毫秒) |
| `emg` | number | 肌电信号值 |
| `batt` | number | 电池电压(V) |
| `acc` | number | 线性加速度(m/s²) |
| `from_mac` | string | 发送设备MAC地址 |

### 电池状态指示

- **绿色** (>3.8V): 电量充足
- **橙色** (3.5-3.8V): 电量中等
- **红色** (<3.5V): 电量不足，需要充电

### 设备状态

- **在线**: 设备正常发送数据(绿色徽章)
- **离线**: 超过5秒未收到数据(灰色徽章)

## 🔧 API接口

### REST API

```bash
# 获取可用串口列表
GET /api/serial/ports

# 连接串口
POST /api/serial/connect
{
  "port": "/dev/cu.usbserial-0001",
  "baudrate": 115200
}

# 断开串口
POST /api/serial/disconnect

# 获取串口状态
GET /api/serial/status
```

### WebSocket API

```javascript
// 连接串口数据流
const ws = new WebSocket('ws://localhost:8000/ws/serial')

ws.onmessage = (event) => {
  const message = JSON.parse(event.data)

  if (message.type === 'data') {
    // 传感器数据
    const data = message.payload
    console.log(`设备${data.dev}: EMG=${data.emg}, ACC=${data.acc}`)
  }

  if (message.type === 'status') {
    // 连接状态更新
    console.log(`串口状态: ${message.connected}`)
  }
}
```

## 🐛 常见问题

### 1. 找不到串口设备

**解决方案**:
- 检查ESP32是否正确连接
- 检查USB线是否支持数据传输(不是纯充电线)
- macOS: 检查是否安装了CH340/CP210x驱动
- 点击"刷新"按钮重新扫描

### 2. 连接失败

**解决方案**:
```bash
# 检查串口是否被占用
lsof | grep usbserial

# 关闭占用串口的程序
kill <PID>
```

### 3. 数据未显示

**检查清单**:
- [ ] 后端服务是否正常运行
- [ ] 串口是否已连接(查看状态指示器)
- [ ] ESP32是否正常发送数据
- [ ] 检查浏览器控制台是否有错误

### 4. 数据格式错误

ESP32必须发送标准JSON格式，每行一个JSON对象：
```cpp
// 正确 ✓
Serial.println("{\"dev\":1,\"seq\":123,\"tx_ms\":1000,\"emg\":1.23,\"batt\":3.85,\"acc\":0.05,\"from_mac\":\"AA:BB:CC:DD:EE:FF\"}");

// 错误 ✗
Serial.print("dev=1 emg=1.23");  // 不是JSON格式
```

## 📈 性能优化

### 1. 数据缓冲

后端使用1000个数据点的队列缓冲：
```python
data_queue = queue.Queue(maxsize=1000)
```

### 2. 图表性能

前端保留最近100个数据点：
```typescript
const MAX_DATA_POINTS = 100
```

如需调整，修改 `SensorChart.tsx` 中的 `MAX_DATA_POINTS` 常量。

### 3. 采样率

ESP32建议采样率：
- **EMG**: 50Hz (每20ms一次)
- **加速度**: 30Hz (每33ms一次)
- **电池**: 1Hz (每1秒一次)

## 🎯 后续开发建议

1. **数据存储**: 将传感器数据保存到数据库
2. **数据分析**: 添加EMG信号处理和特征提取
3. **报警系统**: 设置阈值，异常数据时发送通知
4. **数据导出**: 支持CSV/Excel导出功能
5. **历史回放**: 查看历史数据和趋势分析

## 📝 技术架构

```
┌─────────────┐      USB串口      ┌──────────────┐
│  ESP32接收器 │ ────115200bps───▶ │   后端服务    │
│  (硬件)     │                   │  (FastAPI)   │
└─────────────┘                   └──────────────┘
                                         │
                                    WebSocket
                                         │
                                         ▼
                                  ┌──────────────┐
                                  │   前端应用    │
                                  │   (React)    │
                                  └──────────────┘
```

### 技术栈

**后端**:
- pyserial: 串口通信
- queue: 数据缓冲
- threading: 后台读取线程
- WebSocket: 实时数据推送

**前端**:
- Recharts: 图表库
- WebSocket API: 实时数据接收
- React Hooks: 状态管理

## 📚 参考资料

- [PySerial文档](https://pyserial.readthedocs.io/)
- [Recharts文档](https://recharts.org/)
- [ESP-NOW协议](https://www.espressif.com/en/products/software/esp-now/overview)
- [FastAPI WebSocket](https://fastapi.tiangolo.com/advanced/websockets/)

---

**需要帮助?** 查看代码注释或联系开发团队。
