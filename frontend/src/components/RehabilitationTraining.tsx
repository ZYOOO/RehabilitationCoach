/**
 * 康复训练组件 - 视频指导+动作对比+AI分析
 */
import { useState, useRef, useEffect } from 'react'
import './RehabilitationTraining.css'

export function RehabilitationTraining() {
  const [isTraining, setIsTraining] = useState(false)
  const [currentPhase, setCurrentPhase] = useState<'ready' | 'training' | 'analyzing' | 'result'>('ready')
  const [analysisResult, setAnalysisResult] = useState<any>(null)
  const [capturedFrames, setCapturedFrames] = useState<string[]>([])
  const [videoConnected, setVideoConnected] = useState(false)
  const [videoError, setVideoError] = useState<string | null>(null)

  const videoRef = useRef<HTMLVideoElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const userVideoRef = useRef<HTMLImageElement>(null)
  const captureIntervalRef = useRef<number | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectTimeoutRef = useRef<number | null>(null)
  const isManualCloseRef = useRef(false)

  // WebSocket视频流连接
  useEffect(() => {
    // 建立WebSocket连接 (视频流)
    const connectWebSocket = () => {
      try {
        console.log('正在建立视频WebSocket连接...')
        const ws = new WebSocket('ws://localhost:8000/ws/video')

        ws.onopen = () => {
          console.log('视频WebSocket连接已建立')
          setVideoConnected(true)
          setVideoError(null)
        }

        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data)

            if (data.type === 'frame' && data.data) {
              // 更新视频帧
              if (userVideoRef.current) {
                userVideoRef.current.src = `data:image/jpeg;base64,${data.data}`
              }
            }
          } catch (err) {
            console.error('解析消息失败:', err)
          }
        }

        ws.onerror = (event) => {
          console.error('WebSocket错误:', event)
          setVideoError('WebSocket连接错误')
          setVideoConnected(false)
        }

        ws.onclose = (event) => {
          console.log('视频WebSocket连接已关闭', event.code, event.reason)
          setVideoConnected(false)

          // 清理引用
          if (wsRef.current === ws) {
            wsRef.current = null
          }

          // 只有在非手动关闭时才重连
          if (!isManualCloseRef.current) {
            console.log('3秒后尝试重新连接...')
            reconnectTimeoutRef.current = window.setTimeout(() => {
              if (!isManualCloseRef.current) {
                connectWebSocket()
              }
            }, 3000)
          }
        }

        wsRef.current = ws
      } catch (err) {
        console.error('创建WebSocket连接失败:', err)
        setVideoError('无法建立WebSocket连接')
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
    }
  }, [])

  // 开始训练
  const startTraining = async () => {
    setIsTraining(true)
    setCurrentPhase('training')
    setCapturedFrames([])

    // 播放示范视频
    if (videoRef.current) {
      videoRef.current.currentTime = 0
      await videoRef.current.play()

      // 开始定时捕获用户动作
      captureIntervalRef.current = window.setInterval(() => {
        captureUserFrame()
      }, 3000) // 每3秒捕获一次
    }
  }

  // 捕获用户当前动作帧
  const captureUserFrame = () => {
    if (!userVideoRef.current) return

    // 从img元素的src直接获取base64数据
    const imgSrc = userVideoRef.current.src
    if (imgSrc && imgSrc.startsWith('data:image/jpeg;base64,')) {
      const frameData = imgSrc.split(',')[1]
      setCapturedFrames(prev => [...prev, frameData])
    }
  }

  // 视频播放结束
  const handleVideoEnd = () => {
    if (captureIntervalRef.current) {
      clearInterval(captureIntervalRef.current)
    }
    analyzeTraining()
  }

  // 分析训练动作
  const analyzeTraining = async () => {
    setCurrentPhase('analyzing')

    try {
      // 获取示范视频的关键时间点
      const demoTimes = capturedFrames.map((_, idx) => idx * 3)

      const response = await fetch('http://localhost:8000/api/rehabilitation/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_images: capturedFrames,
          demo_frame_times: demoTimes,
          exercise_name: '腰椎康复训练'
        })
      })

      const result = await response.json()

      if (result.success) {
        setAnalysisResult(result.analysis)
        setCurrentPhase('result')
      } else {
        console.error('分析失败:', result)
        alert('分析失败，请重试')
        resetTraining()
      }
    } catch (error) {
      console.error('分析请求失败:', error)
      alert('分析请求失败')
      resetTraining()
    }
  }

  // 重置训练
  const resetTraining = () => {
    setIsTraining(false)
    setCurrentPhase('ready')
    setAnalysisResult(null)
    setCapturedFrames([])
    if (captureIntervalRef.current) {
      clearInterval(captureIntervalRef.current)
    }
  }

  // 清理
  useEffect(() => {
    return () => {
      if (captureIntervalRef.current) {
        clearInterval(captureIntervalRef.current)
      }
    }
  }, [])

  return (
    <div className="rehabilitation-container">
      <h2>🏋️ 康复训练指导</h2>

      <div className="training-layout">
        {/* 示范视频 */}
        <div className="demo-video-section">
          <h3>📺 标准示范动作</h3>
          <video
            ref={videoRef}
            className="demo-video"
            src="http://localhost:8000/api/rehabilitation/video"
            onEnded={handleVideoEnd}
            controls={!isTraining}
          />
        </div>

        {/* 用户实时视频 */}
        <div className="user-video-section">
          <h3>📹 你的动作</h3>
          <div className="video-container">
            {videoError && (
              <div className="error-message">
                ⚠️ {videoError}
              </div>
            )}

            <div className="status-indicator">
              <span className={`status-dot ${videoConnected ? 'connected' : 'disconnected'}`}></span>
              <span className="status-text">
                {videoConnected ? '摄像头已连接' : '摄像头未连接'}
              </span>
            </div>

            <img
              ref={userVideoRef}
              className="user-video"
              alt="用户实时视频"
            />

            {!videoConnected && !videoError && (
              <div className="loading-message">
                <div className="spinner"></div>
                <p>正在连接摄像头...</p>
              </div>
            )}
          </div>
          <canvas ref={canvasRef} style={{ display: 'none' }} />
        </div>
      </div>

      {/* 控制面板 */}
      <div className="control-panel">
        {currentPhase === 'ready' && (
          <button className="btn-start" onClick={startTraining}>
            开始训练
          </button>
        )}

        {currentPhase === 'training' && (
          <div className="training-status">
            <div className="spinner"></div>
            <p>训练进行中... 已捕获 {capturedFrames.length} 帧</p>
          </div>
        )}

        {currentPhase === 'analyzing' && (
          <div className="analyzing-status">
            <div className="spinner"></div>
            <p>AI正在分析你的动作...</p>
          </div>
        )}

        {currentPhase === 'result' && analysisResult && (
          <div className="result-panel">
            <h3>✅ 分析结果</h3>

            {analysisResult.score && (
              <div className="score-display">
                <div className="score-circle">
                  <span className="score-value">{analysisResult.score}</span>
                  <span className="score-label">分</span>
                </div>
              </div>
            )}

            {analysisResult.overall_assessment && (
              <div className="assessment">
                <h4>总体评价：</h4>
                <p>{analysisResult.overall_assessment}</p>
              </div>
            )}

            {analysisResult.problems && analysisResult.problems.length > 0 && (
              <div className="problems">
                <h4>⚠️ 发现的问题：</h4>
                <ul>
                  {analysisResult.problems.map((problem: string, idx: number) => (
                    <li key={idx}>{problem}</li>
                  ))}
                </ul>
              </div>
            )}

            {analysisResult.suggestions && analysisResult.suggestions.length > 0 && (
              <div className="suggestions">
                <h4>💡 改进建议：</h4>
                <ul>
                  {analysisResult.suggestions.map((suggestion: string, idx: number) => (
                    <li key={idx}>{suggestion}</li>
                  ))}
                </ul>
              </div>
            )}

            <button className="btn-restart" onClick={resetTraining}>
              再练一次
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
