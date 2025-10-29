/**
 * 实时传感器数据图表组件
 */
import { useEffect, useState, useRef } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import './SensorChart.css'

interface TelemetryData {
  dev: number
  seq: number
  tx_ms: number
  emg: number
  batt: number
  acc: number
  from_mac: string
  recv_time: number
}

interface DeviceChartData {
  time: number
  emg: number
  acc: number
  batt: number
}

interface DeviceStats {
  lastSeq: number
  lastUpdate: number
  battery: number
  status: 'active' | 'inactive'
  macAddress: string
}

export function SensorChart() {
  const [device1Data, setDevice1Data] = useState<DeviceChartData[]>([])
  const [device2Data, setDevice2Data] = useState<DeviceChartData[]>([])
  const [device1Stats, setDevice1Stats] = useState<DeviceStats>({
    lastSeq: 0,
    lastUpdate: 0,
    battery: 0,
    status: 'inactive',
    macAddress: '-'
  })
  const [device2Stats, setDevice2Stats] = useState<DeviceStats>({
    lastSeq: 0,
    lastUpdate: 0,
    battery: 0,
    status: 'inactive',
    macAddress: '-'
  })
  const [ws, setWs] = useState<WebSocket | null>(null)
  const [connected, setConnected] = useState(false)
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectTimeoutRef = useRef<number | null>(null)
  const isManualCloseRef = useRef(false)

  const MAX_DATA_POINTS = 100 // 保持最近100个数据点

  useEffect(() => {
    isManualCloseRef.current = false

    // 建立WebSocket连接
    const connectWebSocket = () => {
      try {
        console.log('正在建立串口数据WebSocket连接...')
        const websocket = new WebSocket('ws://localhost:8000/ws/serial')

        websocket.onopen = () => {
          console.log('串口数据WebSocket已连接')
          setConnected(true)
        }

        websocket.onmessage = (event) => {
          try {
            const message = JSON.parse(event.data)

            if (message.type === 'data') {
              const data: TelemetryData = message.payload

              const newPoint: DeviceChartData = {
                time: data.tx_ms,
                emg: data.emg,
                acc: data.acc,
                batt: data.batt
              }

              // 根据设备ID更新对应的数据
              if (data.dev === 1) {
                setDevice1Data((prev) => {
                  const newData = [...prev, newPoint]
                  return newData.length > MAX_DATA_POINTS
                    ? newData.slice(-MAX_DATA_POINTS)
                    : newData
                })

                setDevice1Stats({
                  lastSeq: data.seq,
                  lastUpdate: Date.now(),
                  battery: data.batt,
                  status: 'active',
                  macAddress: data.from_mac
                })
              } else if (data.dev === 2) {
                setDevice2Data((prev) => {
                  const newData = [...prev, newPoint]
                  return newData.length > MAX_DATA_POINTS
                    ? newData.slice(-MAX_DATA_POINTS)
                    : newData
                })

                setDevice2Stats({
                  lastSeq: data.seq,
                  lastUpdate: Date.now(),
                  battery: data.batt,
                  status: 'active',
                  macAddress: data.from_mac
                })
              }
            }
          } catch (error) {
            console.error('解析串口数据失败:', error)
          }
        }

        websocket.onerror = (error) => {
          console.error('串口数据WebSocket错误:', error)
          setConnected(false)
        }

        websocket.onclose = (event) => {
          console.log('串口数据WebSocket已断开', event.code, event.reason)
          setConnected(false)

          // 清理引用
          if (wsRef.current === websocket) {
            wsRef.current = null
            setWs(null)
          }

          // 只有在非手动关闭时才重连
          if (!isManualCloseRef.current) {
            console.log('3秒后尝试重新连接串口数据WebSocket...')
            reconnectTimeoutRef.current = window.setTimeout(() => {
              if (!isManualCloseRef.current) {
                connectWebSocket()
              }
            }, 3000)
          }
        }

        wsRef.current = websocket
        setWs(websocket)
      } catch (err) {
        console.error('创建串口WebSocket连接失败:', err)
      }
    }

    connectWebSocket()

    // 清理函数
    return () => {
      isManualCloseRef.current = true
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current)
        reconnectTimeoutRef.current = null
      }
      if (wsRef.current) {
        if (wsRef.current.readyState === WebSocket.OPEN || wsRef.current.readyState === WebSocket.CONNECTING) {
          wsRef.current.close()
        }
        wsRef.current = null
      }
      setWs(null)
    }
  }, [])

  // 检查设备活跃状态（超过5秒没有数据则标记为inactive）
  useEffect(() => {
    const interval = setInterval(() => {
      const now = Date.now()
      if (now - device1Stats.lastUpdate > 5000 && device1Stats.status === 'active') {
        setDevice1Stats(prev => ({ ...prev, status: 'inactive' }))
      }
      if (now - device2Stats.lastUpdate > 5000 && device2Stats.status === 'active') {
        setDevice2Stats(prev => ({ ...prev, status: 'inactive' }))
      }
    }, 1000)

    return () => clearInterval(interval)
  }, [device1Stats.lastUpdate, device2Stats.lastUpdate, device1Stats.status, device2Stats.status])

  const getBatteryColor = (voltage: number) => {
    if (voltage > 3.8) return '#00c853' // 绿色
    if (voltage > 3.5) return '#ff9800' // 橙色
    return '#ff5252' // 红色
  }

  // 渲染单个设备的图表组
  const renderDeviceCharts = (deviceNum: 1 | 2, data: DeviceChartData[], stats: DeviceStats) => {
    const color = deviceNum === 1 ? '#8884d8' : '#82ca9d'
    const emgColor = deviceNum === 1 ? '#8884d8' : '#10b981'
    const accColor = deviceNum === 1 ? '#ff7300' : '#8b5cf6'

    return (
      <div className="device-charts">
        {/* 设备状态卡片 */}
        <div className={`device-card ${stats.status}`}>
          <div className="device-header">
            <span className="device-icon">⌚</span>
            <span className="device-name">设备 {deviceNum}</span>
            <span className={`device-status-badge ${stats.status}`}>
              {stats.status === 'active' ? '✓ 在线' : '⚠ 离线'}
            </span>
          </div>
          <div className="device-info">
            <div className="info-row">
              <span className="label">序号:</span>
              <span className="value">{stats.lastSeq}</span>
            </div>
            <div className="info-row">
              <span className="label">电池:</span>
              <span className="value" style={{ color: getBatteryColor(stats.battery) }}>
                {stats.battery.toFixed(2)}V
              </span>
            </div>
            <div className="info-row">
              <span className="label">MAC:</span>
              <span className="value mac">{stats.macAddress.slice(-8)}</span>
            </div>
          </div>
        </div>

        {/* EMG + 加速度图表 */}
        <div className="chart-box">
          <h3>📈 肌电信号 (sEMG)</h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
              <XAxis
                dataKey="time"
                type="number"
                domain={['dataMin', 'dataMax']}
                tick={{ fontSize: 12 }}
                stroke="#666"
              />
              <YAxis tick={{ fontSize: 12 }} stroke="#666" />
              <Tooltip
                contentStyle={{
                  background: 'rgba(255,255,255,0.95)',
                  border: '1px solid #ddd',
                  borderRadius: '4px'
                }}
              />
              <Line
                type="monotone"
                dataKey="emg"
                stroke={emgColor}
                strokeWidth={2}
                dot={false}
                name="EMG"
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-box">
          <h3>🚀 线性加速度 (m/s²)</h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
              <XAxis
                dataKey="time"
                type="number"
                domain={['dataMin', 'dataMax']}
                tick={{ fontSize: 12 }}
                stroke="#666"
              />
              <YAxis tick={{ fontSize: 12 }} stroke="#666" />
              <Tooltip
                contentStyle={{
                  background: 'rgba(255,255,255,0.95)',
                  border: '1px solid #ddd',
                  borderRadius: '4px'
                }}
              />
              <Line
                type="monotone"
                dataKey="acc"
                stroke={accColor}
                strokeWidth={2}
                dot={false}
                name="ACC"
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

      </div>
    )
  }

  return (
    <div className="sensor-chart-container">
      <div className="chart-header">
        <h2>📊 实时传感器数据</h2>
        <div className={`ws-status ${connected ? 'connected' : 'disconnected'}`}>
          <span className="dot"></span>
          {connected ? '数据流已连接' : '数据流未连接'}
        </div>
      </div>

      <div className="devices-grid">
        {/* 设备1 */}
        <div className="device-section">
          {renderDeviceCharts(1, device1Data, device1Stats)}
        </div>

        {/* 设备2 */}
        <div className="device-section">
          {renderDeviceCharts(2, device2Data, device2Stats)}
        </div>
      </div>

      {!connected && (
        <div className="no-data-overlay">
          <div className="spinner"></div>
          <p>等待数据连接...</p>
        </div>
      )}
    </div>
  )
}
