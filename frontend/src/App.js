import React, { useState, useRef, useEffect } from 'react';
import Webcam from 'react-webcam';
import axios from 'axios';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [activeTab, setActiveTab] = useState('recognize');
  const [userName, setUserName] = useState('');
  const [message, setMessage] = useState('');
  const [recognitionResult, setRecognitionResult] = useState(null);
  const [users, setUsers] = useState([]);
  const [attendance, setAttendance] = useState([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isRecognizing, setIsRecognizing] = useState(false);
  const [demoMode, setDemoMode] = useState(false);
  const [uploadedVideo, setUploadedVideo] = useState(null);
  const [isUploadingVideo, setIsUploadingVideo] = useState(false);
  const webcamRef = useRef(null);
  const canvasRef = useRef(null);
  const recognitionIntervalRef = useRef(null);
  const videoFileInputRef = useRef(null);

  useEffect(() => {
    loadUsers();
    loadAttendance();
    checkDemoMode();
  }, []);

  const checkDemoMode = async () => {
    try {
      const response = await axios.get(`${API_URL}/check_demo_mode`);
      setDemoMode(response.data.demo_mode);
      console.log('Demo mode:', response.data.demo_mode);
    } catch (error) {
      console.error('Error checking demo mode:', error);
      setDemoMode(false);
    }
  };

  // Auto-recognition effect
  useEffect(() => {
    if (activeTab === 'recognize' && !isRecognizing) {
      startAutoRecognition();
    } else {
      stopAutoRecognition();
      // Clear canvas when leaving recognize tab
      if (canvasRef.current) {
        const ctx = canvasRef.current.getContext('2d');
        ctx.clearRect(0, 0, canvasRef.current.width, canvasRef.current.height);
      }
    }

    return () => stopAutoRecognition();
  }, [activeTab]);

  const startAutoRecognition = () => {
    setIsRecognizing(true);
    // Run recognition every 2 seconds
    recognitionIntervalRef.current = setInterval(() => {
      autoRecognize();
    }, 2000);
  };

  const stopAutoRecognition = () => {
    setIsRecognizing(false);
    if (recognitionIntervalRef.current) {
      clearInterval(recognitionIntervalRef.current);
      recognitionIntervalRef.current = null;
    }
  };

  const autoRecognize = async () => {
    if (isProcessing) return;

    try {
      let blob;
      
      if (demoMode && activeTab === 'recognize') {
        // Get frame from demo video via backend endpoint
        const response = await fetch(`${API_URL}/get_current_frame`);
        if (!response.ok) {
          console.error('Failed to get frame from demo video');
          return;
        }
        blob = await response.blob();
      } else {
        // Get frame from webcam
        if (!webcamRef.current) return;
        const imageSrc = webcamRef.current.getScreenshot();
        if (!imageSrc) return;
        blob = await fetch(imageSrc).then(r => r.blob());
      }
      
      const formData = new FormData();
      formData.append('file', blob, 'frame.jpg');

      const recognizeResponse = await axios.post(`${API_URL}/recognize`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      setRecognitionResult(recognizeResponse.data);
      
      if (recognizeResponse.data.recognized && recognizeResponse.data.attendance_marked && recognizeResponse.data.attendance_marked.length > 0) {
        setMessage(`✅ ${recognizeResponse.data.message}`);
        loadAttendance();
        
        // Clear message after 3 seconds
        setTimeout(() => setMessage(''), 3000);
      }

      // Draw bounding boxes on canvas
      if (activeTab === 'recognize') {
        drawBoundingBoxes(recognizeResponse.data);
      }
    } catch (error) {
      console.error('Auto-recognition error:', error);
    }
  };

  const drawBoundingBoxes = (data) => {
    console.log('drawBoundingBoxes called with:', data);
    
    if (!canvasRef.current || !webcamRef.current || !data.results) {
      console.log('Missing refs or results:', {
        canvas: !!canvasRef.current,
        webcam: !!webcamRef.current,
        results: !!data.results
      });
      return;
    }

    const canvas = canvasRef.current;
    const video = webcamRef.current.video;
    
    if (!video) {
      console.log('Video element not found');
      return;
    }

    // Set canvas size to match displayed video size
    const rect = video.getBoundingClientRect();
    canvas.width = rect.width;
    canvas.height = rect.height;
    
    console.log('Canvas size:', canvas.width, 'x', canvas.height);
    console.log('Video rect:', rect);

    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Test: Draw a red border around the entire canvas to verify it's working
    ctx.strokeStyle = 'red';
    ctx.lineWidth = 2;
    ctx.strokeRect(0, 0, canvas.width, canvas.height);
    console.log('Drew test border');

    // Calculate scale factors
    const scaleX = rect.width / 640;  // 640 is the image width sent to backend
    const scaleY = rect.height / 480; // 480 is the image height sent to backend
    
    console.log('Scale factors:', scaleX, scaleY);

    // Draw bounding boxes for each detected face
    data.results.forEach((result, idx) => {
      console.log(`Processing result ${idx}:`, result);
      
      if (result.bbox) {
        const [x1, y1, x2, y2] = result.bbox;
        console.log(`Original bbox: [${x1}, ${y1}, ${x2}, ${y2}]`);
        
        // Scale coordinates to match displayed video size
        const scaledX1 = x1 * scaleX;
        const scaledY1 = y1 * scaleY;
        const scaledX2 = x2 * scaleX;
        const scaledY2 = y2 * scaleY;
        const width = scaledX2 - scaledX1;
        const height = scaledY2 - scaledY1;
        
        console.log(`Scaled bbox: [${scaledX1}, ${scaledY1}, ${scaledX2}, ${scaledY2}], width: ${width}, height: ${height}`);

        // Choose color based on status
        let color = '#e74c3c'; // Red for unknown
        if (result.status === 'marked') {
          color = '#27ae60'; // Green for newly marked
        } else if (result.status === 'already_marked') {
          color = '#f39c12'; // Orange for already marked
        }

        // Draw rectangle
        ctx.strokeStyle = color;
        ctx.lineWidth = 4;
        ctx.strokeRect(scaledX1, scaledY1, width, height);
        console.log('Drew rectangle with color:', color);

        // Draw label background
        const label = result.name;
        const confidence = result.confidence ? ` ${result.confidence.toFixed(0)}%` : '';
        const text = label + confidence;
        
        ctx.font = 'bold 18px Arial';
        const textWidth = ctx.measureText(text).width;
        const padding = 10;
        const labelHeight = 35;
        
        // Draw background for label
        ctx.fillStyle = color;
        ctx.fillRect(scaledX1, scaledY1 - labelHeight, textWidth + padding * 2, labelHeight);

        // Draw label text
        ctx.fillStyle = 'white';
        ctx.textBaseline = 'middle';
        ctx.fillText(text, scaledX1 + padding, scaledY1 - labelHeight / 2);

        // Draw status indicator
        const statusText = result.status === 'marked' ? '✓ Marked' : 
                          result.status === 'already_marked' ? '⏰ Already marked' : 
                          '? Unknown';
        ctx.font = 'bold 14px Arial';
        const statusWidth = ctx.measureText(statusText).width;
        
        ctx.fillStyle = color;
        ctx.fillRect(scaledX1, scaledY2, statusWidth + padding * 2, 30);
        
        ctx.fillStyle = 'white';
        ctx.fillText(statusText, scaledX1 + padding, scaledY2 + 15);
        
        console.log('Finished drawing face', idx);
      } else {
        console.log(`Result ${idx} has no bbox`);
      }
    });
    
    console.log('Finished drawing all bounding boxes');
  };

  const loadUsers = async () => {
    try {
      const response = await axios.get(`${API_URL}/users`);
      setUsers(response.data.users);
    } catch (error) {
      console.error('Error loading users:', error);
    }
  };

  const loadAttendance = async () => {
    try {
      const response = await axios.get(`${API_URL}/attendance/today`);
      setAttendance(response.data.attendance);
    } catch (error) {
      console.error('Error loading attendance:', error);
    }
  };

  const captureAndRegister = async () => {
    if (!userName.trim()) {
      setMessage('Please enter a name');
      return;
    }

    if (!webcamRef.current) {
      setMessage('Camera not ready. Please refresh the page.');
      return;
    }

    setIsProcessing(true);
    setMessage('');

    try {
      const imageSrc = webcamRef.current.getScreenshot();
      
      if (!imageSrc) {
        setMessage('Failed to capture image. Please try again.');
        setIsProcessing(false);
        return;
      }
      
      const blob = await fetch(imageSrc).then(r => r.blob());
      
      const formData = new FormData();
      formData.append('file', blob, 'face.jpg');
      formData.append('name', userName);

      const response = await axios.post(`${API_URL}/register?name=${userName}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      setMessage(`✅ ${response.data.message}`);
      setUserName('');
      loadUsers();
    } catch (error) {
      setMessage(`❌ ${error.response?.data?.detail || 'Registration failed'}`);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleVideoUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    // Check if it's a video file
    if (!file.type.startsWith('video/')) {
      setMessage('❌ Please upload a video file');
      return;
    }

    setIsUploadingVideo(true);
    setMessage('📤 Uploading video...');

    try {
      const formData = new FormData();
      formData.append('video', file);

      const response = await axios.post(`${API_URL}/upload_video`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      setMessage('✅ Video uploaded! Processing faces...');
      setUploadedVideo(file.name);
      
      // Reload demo mode to use the new video
      await checkDemoMode();
      
      setMessage('✅ Video ready for recognition');
    } catch (error) {
      setMessage(`❌ ${error.response?.data?.detail || 'Video upload failed'}`);
    } finally {
      setIsUploadingVideo(false);
    }
  };

  const captureAndRecognize = async () => {
    if (!webcamRef.current) {
      setMessage('Camera not ready. Please refresh the page.');
      return;
    }

    setIsProcessing(true);
    setMessage('');
    setRecognitionResult(null);

    try {
      const imageSrc = webcamRef.current.getScreenshot();
      
      if (!imageSrc) {
        setMessage('Failed to capture image. Please try again.');
        setIsProcessing(false);
        return;
      }
      
      const blob = await fetch(imageSrc).then(r => r.blob());
      
      const formData = new FormData();
      formData.append('file', blob, 'face.jpg');

      const response = await axios.post(`${API_URL}/recognize`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      setRecognitionResult(response.data);
      
      if (response.data.recognized) {
        setMessage(`✅ ${response.data.message}`);
        loadAttendance();
      } else {
        setMessage(`❌ ${response.data.message}`);
      }
    } catch (error) {
      setMessage(`❌ ${error.response?.data?.detail || 'Recognition failed'}`);
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="App">
      <header className="header">
        <div className="header-content">
          <div className="header-icon">👤</div>
          <div className="header-text">
            <h1>Face Recognition Attendance System</h1>
            <p>AI-powered real-time attendance tracking</p>
          </div>
        </div>
      </header>

      <div className="tabs">
        <div className="tabs-container">
          <button 
            className={activeTab === 'recognize' ? 'active' : ''} 
            onClick={() => setActiveTab('recognize')}
          >
            Mark Attendance
          </button>
          <button 
            className={activeTab === 'register' ? 'active' : ''} 
            onClick={() => setActiveTab('register')}
          >
            Register User
          </button>
          <button 
            className={activeTab === 'dashboard' ? 'active' : ''} 
            onClick={() => setActiveTab('dashboard')}
          >
            Dashboard
          </button>
        </div>
      </div>

      <div className="content">
        {(activeTab === 'recognize' || activeTab === 'register') && (
          <div className="camera-section">
            <div className="camera-panel">
              <h2 className="panel-title">
                {activeTab === 'register' ? 'Upload Face Image' : 'Camera Feed'}
              </h2>
              <div className="webcam-container">
                <div style={{ position: 'relative', display: 'inline-block', width: '100%' }}>
                  {activeTab === 'recognize' && demoMode ? (
                    // Demo video mode - ONLY on Mark Attendance tab
                    <img
                      ref={webcamRef}
                      src="http://localhost:8000/video_feed"
                      alt="Video Feed"
                      style={{ 
                        width: '100%', 
                        height: 'auto', 
                        display: 'block',
                        position: 'relative',
                        zIndex: 1,
                        borderRadius: '8px'
                      }}
                      onLoad={() => console.log('Demo video feed loaded')}
                      onError={(e) => {
                        console.error('Video feed error:', e);
                        setMessage('❌ Video feed error. Check backend console.');
                      }}
                    />
                  ) : (
                    // Webcam mode - for Register tab OR when no demo video
                    <Webcam
                      ref={webcamRef}
                      audio={false}
                      screenshotFormat="image/jpeg"
                      style={{ 
                        width: '100%', 
                        height: 'auto', 
                        display: 'block',
                        position: 'relative',
                        zIndex: 1,
                        borderRadius: '8px'
                      }}
                      videoConstraints={{ 
                        width: 640, 
                        height: 480, 
                        facingMode: "user" 
                      }}
                      onUserMediaError={(error) => {
                        console.error('Camera error:', error);
                        setMessage('❌ Camera access denied. Please allow camera permissions.');
                      }}
                    />
                  )}
                  {activeTab === 'recognize' && (
                    <canvas
                      ref={canvasRef}
                      style={{
                        position: 'absolute',
                        top: 0,
                        left: 0,
                        width: '100%',
                        height: '100%',
                        pointerEvents: 'none',
                        zIndex: 2
                      }}
                    />
                  )}
                  {activeTab === 'recognize' && isRecognizing && (
                    <div style={{
                      position: 'absolute',
                      top: 10,
                      right: 10,
                      background: 'rgba(231, 76, 60, 0.9)',
                      color: 'white',
                      padding: '8px 16px',
                      borderRadius: '20px',
                      fontSize: '14px',
                      fontWeight: 'bold',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      boxShadow: '0 2px 8px rgba(0,0,0,0.2)',
                      zIndex: 3
                    }}>
                      <span style={{ 
                        width: '8px', 
                        height: '8px', 
                        background: 'white', 
                        borderRadius: '50%',
                        animation: 'pulse 1.5s infinite'
                      }}></span>
                      Live Recognition
                    </div>
                  )}
                </div>
              </div>

              {activeTab === 'register' && (
                <div className="register-form">
                  <input
                    type="text"
                    placeholder="Enter full name"
                    value={userName}
                    onChange={(e) => setUserName(e.target.value)}
                    disabled={isProcessing}
                  />
                  <button onClick={captureAndRegister} disabled={isProcessing}>
                    {isProcessing ? 'Processing...' : 'Capture & Register'}
                  </button>
                </div>
              )}

              {activeTab === 'recognize' && (
                <div className="recognize-info">
                  <p style={{ textAlign: 'center', color: '#666', fontSize: '0.9rem', marginBottom: '15px' }}>
                    🎯 Automatic face detection is active. Stand in front of the camera to mark attendance.
                  </p>
                  <div style={{ textAlign: 'center' }}>
                    <input
                      type="file"
                      ref={videoFileInputRef}
                      accept="video/*"
                      style={{ display: 'none' }}
                      onChange={handleVideoUpload}
                    />
                    <button
                      onClick={() => videoFileInputRef.current.click()}
                      disabled={isUploadingVideo}
                      style={{
                        background: 'linear-gradient(135deg, #e74c3c 0%, #c0392b 100%)',
                        color: 'white',
                        border: 'none',
                        padding: '12px 24px',
                        borderRadius: '8px',
                        fontSize: '14px',
                        fontWeight: 'bold',
                        cursor: isUploadingVideo ? 'not-allowed' : 'pointer',
                        opacity: isUploadingVideo ? 0.6 : 1,
                        boxShadow: '0 4px 6px rgba(0,0,0,0.1)',
                        transition: 'all 0.3s ease'
                      }}
                      onMouseOver={(e) => {
                        if (!isUploadingVideo) {
                          e.target.style.transform = 'translateY(-2px)';
                          e.target.style.boxShadow = '0 6px 12px rgba(0,0,0,0.15)';
                        }
                      }}
                      onMouseOut={(e) => {
                        e.target.style.transform = 'translateY(0)';
                        e.target.style.boxShadow = '0 4px 6px rgba(0,0,0,0.1)';
                      }}
                    >
                      {isUploadingVideo ? '📤 Uploading...' : '📹 Upload Video for Recognition'}
                    </button>
                    {uploadedVideo && (
                      <p style={{ marginTop: '10px', color: '#27ae60', fontSize: '0.85rem' }}>
                        ✅ Using: {uploadedVideo}
                      </p>
                    )}
                  </div>
                </div>
              )}
            </div>

            <div className="results-panel">
              <h2 className="panel-title">
                {activeTab === 'register' ? 'Registration Status' : 'Recognition Results'}
              </h2>
              
              {!message && !recognitionResult && (
                <div className="results-placeholder">
                  <div className="results-placeholder-icon">📊</div>
                  <p>
                    {activeTab === 'register' 
                      ? 'Enter name and capture image to register' 
                      : 'Automatic face detection active. Detected faces will appear here.'}
                  </p>
                </div>
              )}

              {message && (
                <div className={`message ${message.includes('✅') ? 'success' : 'error'}`}>
                  {message}
                </div>
              )}

              {recognitionResult && recognitionResult.results && recognitionResult.results.length > 0 && (
                <div className="recognition-result">
                  <h3>Detected {recognitionResult.faces_detected} face(s)</h3>
                  <div className="faces-list">
                    {recognitionResult.results.map((result, idx) => (
                      <div key={idx} className="face-result">
                        <div className="face-name">
                          {result.status === 'marked' && '✅ '}
                          {result.status === 'already_marked' && '⏰ '}
                          {result.status === 'not_recognized' && '❓ '}
                          {result.name}
                        </div>
                        <div className="face-details">
                          {result.status === 'marked' && <span>Attendance marked</span>}
                          {result.status === 'already_marked' && <span>Already marked today</span>}
                          {result.status === 'not_recognized' && <span>Not registered</span>}
                          {result.confidence && <span> • {result.confidence.toFixed(1)}%</span>}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {recognitionResult && recognitionResult.recognized && !recognitionResult.results && (
                <div className="recognition-result">
                  <h3>Welcome, {recognitionResult.user}!</h3>
                  <p>Time: {new Date(recognitionResult.attendance_time).toLocaleTimeString()}</p>
                  {recognitionResult.confidence && (
                    <p>Confidence: {(recognitionResult.confidence).toFixed(1)}%</p>
                  )}
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === 'dashboard' && (
          <div className="dashboard">
            <div className="stats-grid">
              <div className="stat-card">
                <h3>Total Users</h3>
                <div className="stat-value">{users.length}</div>
              </div>
              <div className="stat-card">
                <h3>Today's Attendance</h3>
                <div className="stat-value">{attendance.length}</div>
              </div>
              <div className="stat-card">
                <h3>Attendance Rate</h3>
                <div className="stat-value">
                  {users.length > 0 ? Math.round((attendance.length / users.length) * 100) : 0}%
                </div>
              </div>
            </div>

            <div className="data-section">
              <div className="data-card">
                <h3>Registered Users ({users.length})</h3>
                <div className="data-list">
                  {users.length === 0 ? (
                    <div style={{textAlign: 'center', color: '#999', padding: '20px'}}>
                      No users registered yet
                    </div>
                  ) : (
                    users.map(user => (
                      <div key={user.id} className="data-item">
                        <span className="user-name">{user.name}</span>
                        <span className="user-date">
                          {new Date(user.registered_at).toLocaleDateString()}
                        </span>
                      </div>
                    ))
                  )}
                </div>
              </div>

              <div className="data-card">
                <h3>Today's Attendance ({attendance.length})</h3>
                <div className="data-list">
                  {attendance.length === 0 ? (
                    <div style={{textAlign: 'center', color: '#999', padding: '20px'}}>
                      No attendance marked today
                    </div>
                  ) : (
                    attendance.map((record, idx) => (
                      <div key={idx} className="data-item">
                        <span className="user-name">{record.name}</span>
                        <span className="user-date">
                          {new Date(record.timestamp).toLocaleTimeString()}
                        </span>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
