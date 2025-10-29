/**
 * 串口选择器组件
 */
import { useState, useEffect } from 'react'
import { createPortal } from 'react-dom'
import './SerialPortSelector.css'

interface SerialPort {
  device: string
  description: string
  manufacturer: string
}

interface SerialPortSelectorProps {
  onConnect: (port: string) => void
  onDisconnect: () => void
  connected: boolean
  currentPort: string | null
}

export function SerialPortSelector({ onConnect, onDisconnect, connected, currentPort }: SerialPortSelectorProps) {
  const [ports, setPorts] = useState<SerialPort[]>([])
  const [loading, setLoading] = useState(false)
  const [showModal, setShowModal] = useState(false)

  const fetchPorts = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:8000/api/serial/ports')
      const data = await response.json()
      if (data.success) {
        setPorts(data.ports)
      }
    } catch (error) {
      console.error('获取串口列表失败:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (showModal) {
      fetchPorts()
    }
  }, [showModal])

  const handleConnect = async (port: string) => {
    try {
      const response = await fetch('http://localhost:8000/api/serial/connect', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ port, baudrate: 115200 }),
      })
      const data = await response.json()
      if (data.success) {
        onConnect(port)
        setShowModal(false)
      }
    } catch (error) {
      console.error('连接串口失败:', error)
    }
  }

  const handleDisconnect = async () => {
    try {
      await fetch('http://localhost:8000/api/serial/disconnect', {
        method: 'POST',
      })
      onDisconnect()
    } catch (error) {
      console.error('断开串口失败:', error)
    }
  }

  return (
    <>
      <div className="serial-status">
        <button className="btn-serial" onClick={() => setShowModal(true)}>
          <span className={`serial-dot ${connected ? 'connected' : 'disconnected'}`}></span>
          <span className="serial-text">
            {connected ? `串口: ${currentPort?.split('/').pop()}` : '串口设置'}
          </span>
        </button>
      </div>

      {showModal && createPortal(
        <div className="modal-overlay" role="dialog" aria-modal="true">
          <div className="modal-backdrop" onClick={() => setShowModal(false)} />
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>🔌 串口设置</h2>
              <button className="btn icon-btn" onClick={() => setShowModal(false)} aria-label="关闭串口设置">
                ✕
              </button>
            </div>

            {connected && (
              <div className="connected-info">
                <div className="info-text">
                  ✓ 已连接: {currentPort}
                </div>
                <button className="btn btn-danger" onClick={handleDisconnect}>
                  断开连接
                </button>
              </div>
            )}

            <div className="ports-header">
              <h3>可用串口设备</h3>
              <button className="btn btn-ghost" onClick={fetchPorts} disabled={loading}>
                {loading ? '⌛ 刷新中...' : '🔄 刷新'}
              </button>
            </div>

            {ports.length === 0 ? (
              <div className="no-ports">
                <div className="icon">🔍</div>
                <div>未发现串口设备</div>
                <div className="hint">请检查ESP32接收器是否已连接</div>
              </div>
            ) : (
              <div className="ports-list" role="listbox">
                {ports.map((port) => (
                  <button
                    key={port.device}
                    type="button"
                    className={`port-item ${currentPort === port.device ? 'active' : ''}`}
                    onClick={() => !connected && handleConnect(port.device)}
                    disabled={connected && currentPort === port.device}
                  >
                    <span className="port-device">{port.device}</span>
                    <span className="port-description">
                      {port.description}
                      {port.manufacturer !== 'Unknown' && ` • ${port.manufacturer}`}
                    </span>
                  </button>
                ))}
              </div>
            )}

            <div className="modal-footer">
              <button className="btn btn-primary" onClick={() => setShowModal(false)}>
                关闭
              </button>
            </div>
          </div>
        </div>,
        document.body
      )}
    </>
  )
}
