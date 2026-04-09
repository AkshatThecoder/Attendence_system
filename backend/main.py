from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import numpy as np
import cv2
from datetime import datetime
import json
from pathlib import Path
from insightface.app import FaceAnalysis

app = FastAPI(title="Face Recognition Attendance API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
FACES_DIR = DATA_DIR / "faces"
FACES_DIR.mkdir(exist_ok=True)
VIDEO_DIR = Path("demo_video")
VIDEO_DIR.mkdir(exist_ok=True)
USERS_FILE = DATA_DIR / "users.json"
ATTENDANCE_FILE = DATA_DIR / "attendance.json"

users_db = {}
attendance_db = []

# Initialize InsightFace
print("🔄 Loading InsightFace model (this may take a minute on first run)...")
face_app = FaceAnalysis(providers=['CPUExecutionProvider'])
face_app.prepare(ctx_id=0, det_size=(640, 640))
print("✅ InsightFace model loaded successfully!")

# Video streaming
VIDEO_PATH = VIDEO_DIR / "demo_video.mp4"
video_capture_display = None  # For video feed display
video_capture_recognition = None  # For recognition
video_frame_count = 0
current_frame_cache = None  # Cache the current frame being displayed

def get_video_capture_display():
    """Get or create video capture object for display"""
    global video_capture_display
    
    if not VIDEO_PATH.exists():
        return None
    
    if video_capture_display is None or not video_capture_display.isOpened():
        video_capture_display = cv2.VideoCapture(str(VIDEO_PATH))
    
    return video_capture_display

def get_video_capture_recognition():
    """Get or create video capture object for recognition"""
    global video_capture_recognition
    
    if not VIDEO_PATH.exists():
        return None
    
    if video_capture_recognition is None or not video_capture_recognition.isOpened():
        video_capture_recognition = cv2.VideoCapture(str(VIDEO_PATH))
    
    return video_capture_recognition

def generate_video_frames():
    """Generate video frames for streaming"""
    global current_frame_cache
    
    if not VIDEO_PATH.exists():
        return
    
    cap = get_video_capture_display()
    if cap is None:
        return
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 15  # Use the actual FPS from your video
    
    frame_delay = 1.0 / fps
    
    while True:
        success, frame = cap.read()
        if not success:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue
        
        # Resize to match expected dimensions
        frame = cv2.resize(frame, (640, 480))
        
        # Cache this frame for recognition
        current_frame_cache = frame.copy()
        
        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        import time
        time.sleep(frame_delay)

@app.get("/check_demo_mode")
async def check_demo_mode():
    """Check if demo video exists"""
    return {"demo_mode": VIDEO_PATH.exists(), "video_path": str(VIDEO_PATH)}

@app.get("/video_feed")
async def video_feed():
    """Stream demo video feed"""
    return StreamingResponse(
        generate_video_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

@app.get("/get_current_frame")
async def get_current_frame():
    """Get current frame from video for recognition"""
    global current_frame_cache
    
    if not VIDEO_PATH.exists():
        raise HTTPException(status_code=404, detail="Demo video not found")
    
    # If we have a cached frame from the display stream, use it
    if current_frame_cache is not None:
        frame = current_frame_cache
    else:
        # Fallback: read from recognition capture
        cap = get_video_capture_recognition()
        if cap is None:
            raise HTTPException(status_code=500, detail="Failed to open video")
        
        success, frame = cap.read()
        
        if not success:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            success, frame = cap.read()
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to read video frame")
        
        frame = cv2.resize(frame, (640, 480))
    
    # Encode as JPEG
    ret, buffer = cv2.imencode('.jpg', frame)
    
    print(f"📸 Sending frame for recognition (shape: {frame.shape})")
    
    from fastapi.responses import Response
    return Response(content=buffer.tobytes(), media_type="image/jpeg")

def load_data():
    global users_db, attendance_db
    if USERS_FILE.exists():
        users_db = json.loads(USERS_FILE.read_text())
    if ATTENDANCE_FILE.exists():
        attendance_db = json.loads(ATTENDANCE_FILE.read_text())

def save_users():
    USERS_FILE.write_text(json.dumps(users_db, indent=2))

def save_attendance():
    ATTENDANCE_FILE.write_text(json.dumps(attendance_db, indent=2))

def compare_embeddings(emb1, emb2):
    """Compare two face embeddings using cosine similarity"""
    emb1 = np.array(emb1)
    emb2 = np.array(emb2)
    
    # Cosine similarity
    similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
    
    return float(similarity)

load_data()

@app.get("/")
def root():
    return {"message": "Face Recognition Attendance System (InsightFace)", "status": "running"}

@app.post("/upload_video")
async def upload_video(video: UploadFile = File(...)):
    """Upload a video file for face recognition"""
    try:
        # Validate file type
        if not video.content_type.startswith('video/'):
            raise HTTPException(status_code=400, detail="File must be a video")
        
        # Save the uploaded video
        video_path = VIDEO_DIR / "demo_video.mp4"
        
        # Read and save video
        contents = await video.read()
        with open(video_path, 'wb') as f:
            f.write(contents)
        
        print(f"✅ Video uploaded: {video.filename} -> {video_path}")
        
        # Verify video can be opened
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            video_path.unlink()  # Delete invalid video
            raise HTTPException(status_code=400, detail="Invalid video file. Please upload a valid video.")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()
        
        return {
            "message": "Video uploaded successfully",
            "filename": video.filename,
            "fps": fps,
            "frames": frame_count,
            "duration": f"{frame_count/fps:.2f}s" if fps > 0 else "unknown"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Video upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/register")
async def register_user(name: str, file: UploadFile = File(...)):
    """Register a new user with their face"""
    try:
        # Read image
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Detect faces and get embeddings
        faces = face_app.get(image)
        
        if len(faces) == 0:
            raise HTTPException(status_code=400, detail="No face detected. Please ensure good lighting and face the camera directly.")
        
        # Use the largest face (by bounding box area)
        face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
        
        # Get embedding (512-dimensional vector from ArcFace)
        embedding = face.embedding
        
        # Store user
        user_id = f"user_{len(users_db) + 1}"
        face_path = FACES_DIR / f"{user_id}.jpg"
        cv2.imwrite(str(face_path), image)
        
        users_db[user_id] = {
            "id": user_id,
            "name": name,
            "face_path": str(face_path),
            "embedding": embedding.tolist(),
            "registered_at": datetime.now().isoformat()
        }
        save_users()
        
        print(f"✅ Registered {name} (embedding size: {len(embedding)})")
        
        return {"message": f"User {name} registered successfully", "user_id": user_id}
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Registration error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/recognize")
async def recognize_face(file: UploadFile = File(...)):
    """Recognize faces and mark attendance for multiple people"""
    try:
        if len(users_db) == 0:
            return {
                "recognized": False, 
                "message": "No users registered yet. Please register first.",
                "faces_detected": 0,
                "results": []
            }
        
        # Read image
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Detect all faces
        faces = face_app.get(image)
        
        if len(faces) == 0:
            return {
                "recognized": False, 
                "message": "No faces detected. Please ensure good lighting and face the camera.",
                "faces_detected": 0,
                "results": []
            }
        
        print(f"🔍 Detected {len(faces)} face(s)")
        
        # Process each face
        recognition_results = []
        attendance_marked = []
        today = datetime.now().date().isoformat()
        
        for idx, face in enumerate(faces):
            embedding = face.embedding
            bbox = face.bbox.astype(int).tolist()  # Get bounding box [x1, y1, x2, y2]
            
            # Compare with all registered users
            best_match = None
            best_similarity = -1.0
            
            for user_id, user_data in users_db.items():
                stored_embedding = user_data["embedding"]
                similarity = compare_embeddings(embedding, stored_embedding)
                
                print(f"  Face {idx+1} vs {user_data['name']}: similarity={similarity:.4f}")
                
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_match = user_data
            
            # InsightFace threshold: 0.4-0.5 is typical for ArcFace
            # 0.45 gives good balance between accuracy and false rejections
            SIMILARITY_THRESHOLD = 0.45
            
            print(f"  Best match: {best_match['name'] if best_match else 'None'} (similarity={best_similarity:.4f}, threshold={SIMILARITY_THRESHOLD})")
            
            if best_match and best_similarity >= SIMILARITY_THRESHOLD:
                user_id = best_match["id"]
                confidence_pct = best_similarity * 100
                
                # Check if already marked today
                recent_attendance = [a for a in attendance_db 
                                   if a["user_id"] == user_id and a["date"] == today]
                
                if recent_attendance:
                    recognition_results.append({
                        "name": best_match["name"],
                        "confidence": float(confidence_pct),
                        "status": "already_marked",
                        "time": recent_attendance[0]["timestamp"],
                        "bbox": bbox
                    })
                else:
                    # Mark attendance
                    attendance_record = {
                        "user_id": user_id,
                        "name": best_match["name"],
                        "timestamp": datetime.now().isoformat(),
                        "date": today,
                        "confidence": float(confidence_pct)
                    }
                    attendance_db.append(attendance_record)
                    attendance_marked.append(best_match["name"])
                    
                    recognition_results.append({
                        "name": best_match["name"],
                        "confidence": float(confidence_pct),
                        "status": "marked",
                        "time": attendance_record["timestamp"],
                        "bbox": bbox
                    })
            else:
                recognition_results.append({
                    "name": "Unknown",
                    "confidence": float(best_similarity * 100) if best_similarity > 0 else 0.0,
                    "status": "not_recognized",
                    "bbox": bbox
                })
        
        # Save attendance
        if len(attendance_marked) > 0:
            save_attendance()
        
        # Build message
        if len(attendance_marked) > 0:
            message = f"✅ Attendance marked for {', '.join(attendance_marked)}"
        elif any(r["status"] == "already_marked" for r in recognition_results):
            already_marked = [r["name"] for r in recognition_results if r["status"] == "already_marked"]
            message = f"Already marked today: {', '.join(already_marked)}"
        else:
            message = "❌ No recognized faces. Please register first."
        
        return {
            "recognized": len(recognition_results) > 0 and any(r["status"] != "not_recognized" for r in recognition_results),
            "message": message,
            "faces_detected": len(faces),
            "results": recognition_results,
            "attendance_marked": attendance_marked
        }
    
    except Exception as e:
        print(f"❌ Recognition error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/users")
def get_users():
    """Get all registered users"""
    return {"users": [{"id": u["id"], "name": u["name"], "registered_at": u["registered_at"]} 
                     for u in users_db.values()]}

@app.get("/attendance")
def get_attendance(date: str = None):
    """Get attendance records"""
    if date:
        records = [a for a in attendance_db if a["date"] == date]
    else:
        records = attendance_db[-50:]
    return {"attendance": records, "total": len(records)}

@app.get("/attendance/today")
def get_today_attendance():
    """Get today's attendance"""
    today = datetime.now().date().isoformat()
    records = [a for a in attendance_db if a["date"] == today]
    return {"date": today, "attendance": records, "total": len(records)}

@app.delete("/reset")
def reset_data():
    """Reset all data"""
    global users_db, attendance_db
    users_db = {}
    attendance_db = []
    save_users()
    save_attendance()
    
    for face_file in FACES_DIR.glob("*.jpg"):
        face_file.unlink()
    
    print("🔄 All data reset")
    return {"message": "All data reset successfully"}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Face Recognition Attendance System with InsightFace")
    print("📍 API: http://localhost:8000")
    print("📖 Docs: http://localhost:8000/docs")
    print(f"👥 Registered users: {len(users_db)}")
    uvicorn.run(app, host="0.0.0.0", port=8000)
