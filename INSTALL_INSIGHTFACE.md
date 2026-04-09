# Installing InsightFace on Windows

## Step 1: Install Visual Studio Build Tools

1. Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Run the installer
3. Select "Desktop development with C++"
4. Click Install (takes ~10-15 minutes)
5. Restart your computer

## Step 2: Install InsightFace

After restarting, run these commands:

```bash
# Install dependencies first
pip install numpy opencv-python

# Install onnxruntime
pip install onnxruntime

# Install insightface
pip install insightface
```

## Step 3: Run the server

```bash
python main.py
```

## Alternative: Use Pre-built Wheel (If Step 1 fails)

If you can't install Visual Studio, try this workaround:

```bash
# Install from GitHub (community-built wheel)
pip install insightface --no-build-isolation --no-deps
pip install numpy opencv-python onnxruntime albumentations scikit-image easydict
```

## Verify Installation

```python
python -c "import insightface; print('InsightFace installed successfully!')"
```
