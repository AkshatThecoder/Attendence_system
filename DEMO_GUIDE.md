# 🎬 Demo Guide - Face Recognition Attendance System

## Quick Setup (5 minutes)

### 1. Backend Setup
```bash
cd backend
pip install -r requirements.txt
python main.py
```

Backend will start at `http://localhost:8000`

### 2. Frontend Setup (New Terminal)
```bash
cd frontend
npm install
npm start
```

Frontend will open at `http://localhost:3000`

## 🎥 Demo Flow for Client

### Step 1: Register Users (30 seconds)
1. Click "➕ Register User" tab
2. Enter name (e.g., "John Doe")
3. Position face in camera
4. Click "📷 Capture & Register"
5. Repeat for 2-3 demo users

### Step 2: Mark Attendance (30 seconds)
1. Click "📸 Mark Attendance" tab
2. Position registered face in camera
3. Click "🔍 Recognize & Mark Attendance"
4. System shows: "Welcome, John Doe!"
5. Try with different registered users

### Step 3: View Dashboard (20 seconds)
1. Click "📊 Dashboard" tab
2. Show:
   - Total registered users
   - Today's attendance count
   - Attendance rate percentage
   - Live attendance log with timestamps

## 🎯 Key Demo Points to Highlight

1. **Real-time Recognition**: Instant face detection and matching
2. **Automatic Attendance**: No manual entry needed
3. **Duplicate Prevention**: Can't mark attendance twice in same day
4. **Live Dashboard**: Real-time updates
5. **Simple Registration**: One-click user enrollment

## 💡 Demo Tips

- Good lighting improves accuracy
- Face camera directly for best results
- Register with clear, front-facing photos
- Show multiple users to demonstrate recognition
- Highlight the "already marked" message for duplicates

## 🚀 What's Working (Demo-Ready)

✅ Real-time webcam feed
✅ Face detection and recognition
✅ User registration with face encoding
✅ Automatic attendance marking
✅ Duplicate prevention (same day)
✅ Live dashboard with stats
✅ Today's attendance log
✅ Registered users list

## 📝 Production Roadmap (Post-Demo)

- PostgreSQL database integration
- WebSocket for real-time updates
- Multiple camera support
- Advanced analytics and reports
- Mobile app integration
- Cloud deployment
- Role-based access control
- Attendance history and exports

## 🐛 Troubleshooting

**Camera not working?**
- Allow browser camera permissions
- Check if another app is using camera

**Face not detected?**
- Ensure good lighting
- Move closer to camera
- Face camera directly

**Recognition failing?**
- Re-register with better quality image
- Adjust tolerance in backend (line 82)

## 📊 Tech Stack Highlights

- **AI**: face_recognition library (dlib + deep learning)
- **Backend**: FastAPI (async, fast, modern)
- **Frontend**: React + WebRTC
- **Storage**: File-based (demo) → PostgreSQL (production)
