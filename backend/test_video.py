"""
Test script to check if faces can be detected in the demo video
Run this to verify your video works before the client demo
"""
import cv2
from pathlib import Path
from insightface.app import FaceAnalysis

# Initialize InsightFace
print("Loading InsightFace model...")
face_app = FaceAnalysis(providers=['CPUExecutionProvider'])
face_app.prepare(ctx_id=0, det_size=(640, 640))
print("Model loaded!\n")

# Load video
VIDEO_PATH = Path("demo_video/demo_video.mp4")

if not VIDEO_PATH.exists():
    print(f"❌ Video not found at: {VIDEO_PATH}")
    print("Please ensure the video is named 'demo_video.mp4' and placed in the demo_video folder")
    exit(1)

print(f"✅ Video found: {VIDEO_PATH}")
print("Analyzing video...\n")

cap = cv2.VideoCapture(str(VIDEO_PATH))

# Get video properties
fps = cap.get(cv2.CAP_PROP_FPS)
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
duration = frame_count / fps if fps > 0 else 0

print(f"Video Properties:")
print(f"  - FPS: {fps}")
print(f"  - Total Frames: {frame_count}")
print(f"  - Duration: {duration:.2f} seconds")
print(f"  - Resolution: {int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))}x{int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))}")
print()

# Test face detection on multiple frames
test_frames = [0, frame_count // 4, frame_count // 2, 3 * frame_count // 4, frame_count - 1]
face_detected_count = 0

for frame_num in test_frames:
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
    success, frame = cap.read()
    
    if not success:
        print(f"⚠️  Frame {frame_num}: Could not read")
        continue
    
    # Detect faces
    faces = face_app.get(frame)
    
    if len(faces) > 0:
        face_detected_count += 1
        print(f"✅ Frame {frame_num} ({frame_num/fps:.1f}s): Detected {len(faces)} face(s)")
        for i, face in enumerate(faces):
            bbox = face.bbox.astype(int)
            print(f"   Face {i+1}: bbox={bbox.tolist()}")
    else:
        print(f"❌ Frame {frame_num} ({frame_num/fps:.1f}s): No faces detected")

cap.release()

print(f"\n{'='*50}")
print(f"Summary:")
print(f"  - Tested {len(test_frames)} frames")
print(f"  - Faces detected in {face_detected_count}/{len(test_frames)} frames")

if face_detected_count > 0:
    print(f"\n✅ SUCCESS! Your video is suitable for the demo.")
    print(f"   Faces were detected in {face_detected_count} out of {len(test_frames)} test frames.")
else:
    print(f"\n❌ WARNING! No faces detected in any test frames.")
    print(f"   Recommendations:")
    print(f"   - Ensure people are facing the camera")
    print(f"   - Check lighting quality")
    print(f"   - Verify faces are clearly visible")
    print(f"   - Try a different video")

print(f"{'='*50}")
