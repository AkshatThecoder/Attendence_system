"""
Video streaming endpoint for demo purposes
Place your demo video as backend/demo_video/demo.mp4
"""
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pathlib import Path
import cv2

router = APIRouter()

VIDEO_PATH = Path("demo_video/demo.mp4")

def generate_frames():
    """Generate video frames"""
    if not VIDEO_PATH.exists():
        return
    
    cap = cv2.VideoCapture(str(VIDEO_PATH))
    
    while True:
        success, frame = cap.read()
        if not success:
            # Loop the video
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue
        
        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@router.get("/video_feed")
async def video_feed():
    """Stream video feed"""
    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )
