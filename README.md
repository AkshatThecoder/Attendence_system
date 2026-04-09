# 🎯 AI Face Recognition Attendance System

A production-ready, real-time face recognition attendance system using InsightFace (ArcFace) for high-accuracy facial recognition. Supports multiple face detection and automatic attendance marking.

![Python](https://img.shields.io/badge/Python-3.10-blue)
![React](https://img.shields.io/badge/React-18.2-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green)
![InsightFace](https://img.shields.io/badge/InsightFace-0.7.3-orange)

## ✨ Features

- 🔍 **Real-time Face Detection**: Detects multiple faces simultaneously
- 🎯 **High Accuracy Recognition**: Uses InsightFace (ArcFace) - industry-standard deep learning model
- 👥 **Multi-Person Support**: Mark attendance for multiple people at once
- 📊 **Live Dashboard**: Real-time attendance statistics and reports
- 🚫 **Duplicate Prevention**: Prevents marking attendance twice in the same day
- 💾 **Simple Storage**: File-based storage for easy deployment (upgradable to PostgreSQL)
- 🎨 **Modern UI**: Clean, responsive interface with professional design

## 🖼️ Screenshots

### Mark Attendance
Real-time face recognition with confidence scores

### Dashboard
Live attendance statistics and user management

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern, fast web framework
- **InsightFace**: State-of-the-art face recognition (ArcFace model)
- **OpenCV**: Computer vision and image processing
- **ONNX Runtime**: Optimized model inference

### Frontend
- **React**: UI framework
- **Axios**: HTTP client
- **react-webcam**: Camera integration

## 📋 Prerequisites

### System Requirements
- **OS**: Windows 10/11, macOS, or Linux
- **Python**: 3.8 - 3.10 (3.10 recommended)
- **Node.js**: 16.x or higher
- **RAM**: 4GB minimum (8GB recommended)
- **Camera**: Webcam or IP camera

### Windows Users - Important!
You need **Visual Studio Build Tools** to install InsightFace:

1. Download: [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
2. Run installer
3. Select "Desktop development with C++"
4. Install (takes ~10-15 minutes)
5. **Restart your computer**

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/attendance-system.git
cd attendance-system
```

### 2. Backend Setup

```bash
# Navigate to backend folder
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the backend server
python main.py
```

The backend will start at `http://localhost:8000`

**First Run**: InsightFace will download models (~100MB) - this is a one-time download.

### 3. Frontend Setup

Open a **new terminal** window:

```bash
# Navigate to frontend folder
cd frontend

# Install dependencies
npm install

# Start the development server
npm start
```

The frontend will open at `http://localhost:3000`

## 📖 Usage Guide

### Step 1: Register Users

1. Click **"Register User"** tab
2. Enter the person's full name
3. Allow camera access when prompted
4. Position face in the camera frame
5. Click **"Capture & Register"**
6. Repeat for all users

**Tips for best results:**
- Good lighting (face the light source)
- Face the camera directly
- Remove glasses if possible
- Neutral expression
- Clear, unobstructed view

### Step 2: Mark Attendance

1. Click **"Mark Attendance"** tab
2. Position face(s) in camera view
3. Click **"Recognize & Mark Attendance"**
4. System will detect and recognize all faces
5. Attendance marked automatically

**Multi-person support**: Multiple people can stand together - the system will recognize and mark attendance for all registered faces simultaneously.

### Step 3: View Dashboard

1. Click **"Dashboard"** tab
2. View:
   - Total registered users
   - Today's attendance count
   - Attendance rate percentage
   - Registered users list
   - Today's attendance log with timestamps

## 🔧 Configuration

### Adjust Recognition Threshold

Edit `backend/main.py` line 127:

```python
SIMILARITY_THRESHOLD = 0.45  # Default: 0.45 (45%)
```

- **Lower** (0.35-0.40): Stricter matching, fewer false positives
- **Higher** (0.50-0.55): More lenient, may increase false positives
- **Recommended**: 0.45 for balanced accuracy

### Change Camera Resolution

Edit `frontend/src/App.js` line 177:

```javascript
videoConstraints={{ 
  width: 640,   // Change resolution
  height: 480, 
  facingMode: "user" 
}}
```

### API Port Configuration

Backend port (default: 8000):
```python
# backend/main.py - last line
uvicorn.run(app, host="0.0.0.0", port=8000)
```

Frontend API URL:
```javascript
// frontend/src/App.js - line 7
const API_URL = 'http://localhost:8000';
```

## 🐛 Troubleshooting

### Camera Not Working

**Issue**: Camera not showing or "Camera access denied" error

**Solutions**:
1. Check browser permissions (click camera icon in address bar)
2. Close other apps using the camera (Zoom, Teams, etc.)
3. Try a different browser (Chrome recommended)
4. Hard refresh: Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)

### InsightFace Installation Failed (Windows)

**Issue**: `error: Microsoft Visual C++ 14.0 or greater is required`

**Solution**:
1. Install Visual Studio Build Tools (see Prerequisites)
2. Restart computer
3. Try installation again

### Low Recognition Accuracy

**Solutions**:
1. Re-register users with better quality images
2. Ensure good lighting during registration
3. Lower the similarity threshold (see Configuration)
4. Register multiple photos per person (run registration 2-3 times)

### Backend Won't Start

**Issue**: `ModuleNotFoundError` or import errors

**Solution**:
```bash
# Ensure virtual environment is activated
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Reinstall dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

## 📁 Project Structure

```
attendance-system/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   └── data/                   # Auto-created on first run
│       ├── faces/              # Stored face images
│       ├── users.json          # User database
│       └── attendance.json     # Attendance records
│
├── frontend/
│   ├── src/
│   │   ├── App.js             # Main React component
│   │   ├── App.css            # Styling
│   │   └── index.js           # Entry point
│   ├── public/
│   │   └── index.html         # HTML template
│   └── package.json           # Node dependencies
│
└── README.md                  # This file
```

## 🔒 Security Notes

- This is a demo system - for production, add authentication
- Store face embeddings securely (consider encryption)
- Use HTTPS in production
- Implement rate limiting on API endpoints
- Add user authentication and role-based access control

## 🚀 Production Deployment

### Upgrade to PostgreSQL

Replace file-based storage with PostgreSQL:

```bash
pip install psycopg2-binary sqlalchemy
```

Update `backend/main.py` to use SQLAlchemy models.

### Deploy Backend

Options:
- **Heroku**: Easy deployment with free tier
- **AWS EC2**: Full control, scalable
- **DigitalOcean**: Simple VPS hosting
- **Railway**: Modern platform with free tier

### Deploy Frontend

Options:
- **Vercel**: Automatic React deployment
- **Netlify**: Free hosting with CI/CD
- **AWS S3 + CloudFront**: Scalable static hosting

## 📊 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

- `POST /register` - Register new user with face image
- `POST /recognize` - Recognize faces and mark attendance
- `GET /users` - Get all registered users
- `GET /attendance/today` - Get today's attendance
- `DELETE /reset` - Reset all data (demo only)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [InsightFace](https://github.com/deepinsight/insightface) - Face recognition models
- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [React](https://reactjs.org/) - UI library

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Email: your.email@example.com

## 🎯 Roadmap

- [ ] PostgreSQL integration
- [ ] User authentication system
- [ ] Mobile app (React Native)
- [ ] Advanced analytics and reports
- [ ] Email notifications
- [ ] Multi-camera support
- [ ] Cloud deployment guides
- [ ] Docker containerization

---

**Made with ❤️ for efficient attendance management**
