# Installing face_recognition on Windows

Since dlib requires C++ compilation, follow these steps:

## Option 1: Pre-built wheel (Recommended)
```bash
pip install https://github.com/z-mahmud22/Dlib_Windows_Python3.x/raw/main/dlib-19.24.1-cp310-cp310-win_amd64.whl
pip install face-recognition
```

## Option 2: If above fails, use the improved OpenCV solution
The current main.py uses an improved OpenCV-based approach that's more accurate than the basic histogram method.
