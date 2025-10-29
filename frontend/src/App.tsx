import { useState } from 'react'
import './App.css'
import { SerialPortSelector } from './components/SerialPortSelector'
import { SensorChart } from './components/SensorChart'
import { RehabilitationTraining } from './components/RehabilitationTraining'

function App() {
  const [serialConnected, setSerialConnected] = useState(false)
  const [serialPort, setSerialPort] = useState<string | null>(null)
  const [currentView, setCurrentView] = useState<'training' | 'sensor'>('training')

  const handleSerialConnect = (port: string) => {
    setSerialConnected(true)
    setSerialPort(port)
  }

  const handleSerialDisconnect = () => {
    setSerialConnected(false)
    setSerialPort(null)
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <div>
            <h1>🏥 AI康复私教</h1>
            <p>腰椎间盘突出症康复辅助系统</p>
          </div>
          <SerialPortSelector
            onConnect={handleSerialConnect}
            onDisconnect={handleSerialDisconnect}
            connected={serialConnected}
            currentPort={serialPort}
          />
        </div>
      </header>

      <main className="app-main">
        <div className="view-toggle">
          <button
            className={`toggle-btn ${currentView === 'training' ? 'active' : ''}`}
            onClick={() => setCurrentView('training')}
          >
            🏋️ 康复训练
          </button>
          <button
            className={`toggle-btn ${currentView === 'sensor' ? 'active' : ''}`}
            onClick={() => setCurrentView('sensor')}
          >
            📊 传感器数据
          </button>
        </div>

        {currentView === 'training' && (
          <div className="training-section">
            <RehabilitationTraining />
          </div>
        )}

        {currentView === 'sensor' && (
          <div className="sensor-section">
            <SensorChart />
          </div>
        )}
      </main>

      <footer className="app-footer">
        <p>© 2025 AI康复私教系统 - 基于MediaPipe姿态识别技术 + ESP32传感器数据采集</p>
      </footer>
    </div>
  )
}

export default App