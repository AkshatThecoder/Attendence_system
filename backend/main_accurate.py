"""
This version uses face_recognition library (dlib-based) for much better accuracy.
Requires: pip install https://github.com/z-mahmud22/Dlib_Windows_Python3.x/raw/main/dlib-19.24.1-cp310-cp310-win_amd64.whl
Then: pip install face-recognition
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
import cv2
from datetime import datetime
import json
from pathlib import Path
import face_recognition

app = FastAPI(title="Face Recognition Attendance API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
FACES_DIR = DATA_DIR / "faces"
FACES_DIR.mkdir(exist_ok=True)
USERS_FILE = DATA_DIR / "users.json"
ATTENDANCE_FILE = DATA_DIR / "attendance.json"

users_db = {}
attendance_db = []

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

load_data()

@app.get("/")
def root():
    return {"message": "Face Recognition Attendance System API (Accurate)", "status": "running"}

@app.post("/register")
async def register_user(name: str, file: UploadFile = File(...)):
    try:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        face_encodings = face_recognition.face_encodings(rgb_image)
        
        if len(face_encodings) == 0:
            raise HTTPException(status_code=400, detail="No face detected")
        
        user_id = f"user_{len(users_db) + 1}"
        face_path = FACES_DIR / f"{user_id}.jpg"
        cv2.imwrite(str(face_path), image)
        
        users_db[user_id] = {
            "id": user_id,
            "name": name,
            "face_path": str(face_path),
            "encoding": face_encodings[0].tolist(),
            "registered_at": datetime.now().isoformat()
        }
        save_users()
        
        print(f"✅ Registered {name}")
        return {"message": f"User {name} registered successfully", "user_id": user_id}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/recognize")
async def recognize_face(file: UploadFile = File(...)):
    try:
        if len(users_db) == 0:
            return {
                "recognized": False,
                "message": "No users registered",
                "faces_detected": 0,
                "results": []
            }
        
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        face_locations = face_recognition.face_locations(rgb_image)
        face_encodings = face_recognition.face_encodings(rgb_image, face_locations)
        
        if len(face_encodings) == 0:
            return {
                "recognized": False,
                "message": "No faces detected",
                "faces_detected": 0,
                "results": []
            }
        
        print(f"🔍 Detected {len(face_encodings)} face(s)")
        
        recognition_results = []
        attendance_marked = []
        today = datetime.now().date().isoformat()
        
        for face_encoding in face_encodings:
            best_match = None
            best_distance = float('inf')
            
            for user_id, user_data in users_db.items():
                known_encoding = np.array(user_data["encoding"])
                distance = face_recognition.face_distance([known_encoding], face_encoding)[0]
                
                print(f"  Distance to {user_data['name']}: {distance:.3f}")
                
                if distance < best_distance:
                    best_distance = distance
                    best_match = user_data
            
            # Threshold: 0.6 is standard (lower = stricter)
            DISTANCE_THRESHOLD = 0.5
            
            if best_match and best_distance < DISTANCE_THRESHOLD:
                user_id = best_match["id"]
                confidence = (1 - best_distance) * 100
                
                recent_attendance = [a for a in attendance_db 
                                   if a["user_id"] == user_id and a["date"] == today]
                
                if recent_attendance:
                    recognition_results.append({
                        "name": best_match["name"],
                        "confidence": float(confidence),
                        "status": "already_marked",
                        "time": recent_attendance[0]["timestamp"]
                    })
                else:
                    attendance_record = {
                        "user_id": user_id,
                        "name": best_match["name"],
                        "timestamp": datetime.now().isoformat(),
                        "date": today,
                        "confidence": float(confidence)
                    }
                    attendance_db.append(attendance_record)
                    attendance_marked.append(best_match["name"])
                    
                    recognition_results.append({
                        "name": best_match["name"],
                        "confidence": float(confidence),
                        "status": "marked",
                        "time": attendance_record["timestamp"]
                    })
            else:
                recognition_results.append({
                    "name": "Unknown",
                    "confidence": float((1 - best_distance) * 100) if best_distance < 1 else 0.0,
                    "status": "not_recognized"
                })
        
        if len(attendance_marked) > 0:
            save_attendance()
        
        if len(attendance_marked) > 0:
            message = f"✅ Attendance marked for {', '.join(attendance_marked)}"
        elif any(r["status"] == "already_marked" for r in recognition_results):
            already_marked = [r["name"] for r in recognition_results if r["status"] == "already_marked"]
            message = f"Already marked today: {', '.join(already_marked)}"
        else:
            message = "❌ No recognized faces"
        
        return {
            "recognized": len(recognition_results) > 0 and any(r["status"] != "not_recognized" for r in recognition_results),
            "message": message,
            "faces_detected": len(face_encodings),
            "results": recognition_results,
            "attendance_marked": attendance_marked
        }
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/users")
def get_users():
    return {"users": [{"id": u["id"], "name": u["name"], "registered_at": u["registered_at"]} 
                     for u in users_db.values()]}

@app.get("/attendance")
def get_attendance(date: str = None):
    if date:
        records = [a for a in attendance_db if a["date"] == date]
    else:
        records = attendance_db[-50:]
    return {"attendance": records, "total": len(records)}

@app.get("/attendance/today")
def get_today_attendance():
    today = datetime.now().date().isoformat()
    records = [a for a in attendance_db if a["date"] == today]
    return {"date": today, "attendance": records, "total": len(records)}

@app.delete("/reset")
def reset_data():
    global users_db, attendance_db
    users_db = {}
    attendance_db = []
    save_users()
    save_attendance()
    
    for face_file in FACES_DIR.glob("*.jpg"):
        face_file.unlink()
    
    return {"message": "All data reset"}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Face Recognition Attendance (Accurate Mode)")
    print("📍 http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
