# Installation Instructions

## For accurate face recognition, install dlib pre-built wheel:

```bash
# Download pre-built dlib wheel for Windows Python 3.10
pip install https://github.com/z-mahmud22/Dlib_Windows_Python3.x/raw/main/dlib-19.24.1-cp310-cp310-win_amd64.whl

# Then install face_recognition
pip install face-recognition

# Run the server
python main_accurate.py
```

## If dlib installation fails, use the current system:
```bash
python main.py
```

The current system works but may have lower accuracy. For production, use the dlib-based version.
