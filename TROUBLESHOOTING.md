# 🛠️ Troubleshooting Guide

Comprehensive solutions for common issues in the Missing Object Detection project.

---

## Table of Contents

1. [Installation Issues](#installation-issues)
2. [Dataset Issues](#dataset-issues)
3. [Training Issues](#training-issues)
4. [Inference Issues](#inference-issues)
5. [GPU Issues](#gpu-issues)
6. [Git & GitHub Issues](#git--github-issues)
7. [Performance Issues](#performance-issues)

---

## Installation Issues

### ❌ `ModuleNotFoundError: No module named 'ultralytics'`

**Cause:** Dependencies not installed

**Solutions:**

```bash
# Solution 1: Install from requirements.txt
pip install -r requirements.txt

# Solution 2: Install directly
pip install ultralytics>=8.0.0

# Solution 3: Upgrade pip first (sometimes helps)
pip install --upgrade pip
pip install -r requirements.txt
```

**Verify:**
```bash
python -c "from ultralytics import YOLO; print('✅ Success')"
```

---

### ❌ `python: command not found` or `'python' is not recognized`

**Cause:** Python not in PATH or wrong Python version

**Solutions:**

**macOS/Linux:**
```bash
# Check Python installation
which python3
which python

# Use full path
/usr/bin/python3 # or wherever python is located
/usr/local/bin/python3

# Create alias in ~/.bash_profile or ~/.zshrc:
alias python=/usr/local/bin/python3
alias pip=/usr/local/bin/pip3
```

**Windows:**
```bash
# Check if Python is installed
python --version

# If not found, add Python to PATH:
# 1. Go to System Properties > Environment Variables
# 2. Add C:\Users\YourUsername\AppData\Local\Programs\Python\Python311
# 3. Restart terminal

# Or use python3 instead of python
python3 --version
```

---

### ❌ `Permission denied` on macOS/Linux

**Cause:** Virtual environment not activated or permission issues

**Solutions:**

```bash
# Make sure virtual environment is activated
source venv/bin/activate  # Should see (venv) in prompt

# Or use sudo (not recommended for venv)
sudo pip install -r requirements.txt

# Better: Set up Python correctly
chmod +x venv/bin/activate
source venv/bin/activate
```

---

### ❌ `pip: command not found`

**Cause:** pip not installed or not in PATH

**Solutions:**

```bash
# Install pip
python -m pip install --upgrade pip

# Use it directly
python -m pip install -r requirements.txt

# Verify pip is working
python -m pip --version
```

---

## Dataset Issues

### ❌ `FileNotFoundError: dataset not found`

**Cause:** Dataset not downloaded or in wrong location

**Solutions:**

```bash
# Check if dataset folder exists
ls -la dataset/

# Create dataset folder if missing
mkdir -p dataset

# Download from Roboflow and extract:
# 1. Go to https://universe.roboflow.com/dsjourney/empty-spaces-detection-in-shelf-data
# 2. Click "Download"
# 3. Select "YOLO format"
# 4. Unzip into dataset/ folder

# Verify structure
ls dataset/train/images | head -5     # Should show image files
ls dataset/train/labels | head -5     # Should show .txt files
ls dataset/data.yaml                  # Should exist
```

---

### ❌ `TypeError: 'NoneType' object is not subscriptable` during training

**Cause:** data.yaml is missing or malformed

**Solutions:**

```bash
# Check if data.yaml exists
ls -la dataset/data.yaml

# View its contents
cat dataset/data.yaml

# Should contain:
# path: /path/to/dataset
# train: train/images
# val: valid/images
# test: test/images
# nc: 1
# names: ['empty']

# If missing, recreate it:
# Edit data.yaml manually with correct paths
```

---

### ❌ `No labels found in dataset`

**Cause:** Labels folder is empty or missing

**Solutions:**

```bash
# Check label files
ls dataset/train/labels/ | wc -l

# Should match number of images
ls dataset/train/images/ | wc -l

# Verify label format (YOLO format: class x_center y_center width height)
head dataset/train/labels/*.txt

# Should show something like:
# 0 0.5 0.5 0.3 0.4

# If all empty, re-download dataset from Roboflow
```

---

## Training Issues

### ❌ `RuntimeError: CUDA out of memory` or GPU memory error

**Cause:** Batch size too large for GPU

**Solutions:**

```bash
# In train.py, reduce BATCH_SIZE:

# Try these values (smaller = less memory):
BATCH_SIZE = 4      # Try this first
BATCH_SIZE = 8      # Or this
BATCH_SIZE = 16     # Original

# Also reduce IMGSZ:
IMGSZ = 416         # Instead of 640

# Restart training:
python train.py
```

**Alternative:**
```bash
# Use CPU instead (slower but works)
# In train.py:
DEVICE = 'cpu'
```

---

### ❌ `Loss not decreasing` or `Loss = NaN`

**Cause:** Learning rate too high, bad data, or divergence

**Solutions:**

```bash
# Check data quality
# Verify label files are valid:
for f in dataset/train/labels/*.txt; do
  # Each line should have format: class_id x y w h
  head "$f"
done

# If Learning Rate is issue, reduce it
# In train.py, modify training args:
# args = {..., 'lr0': 0.001, ...}  # Reduce from 0.01

# Try restarting training
python train.py
```

---

### ❌ `Training too slow on CPU`

**Cause:** CPU training is inherently slow; parameters too large

**Solutions:**

```bash
# Option 1: Get a GPU (100x faster)
# Check if GPU available:
python -c "import torch; print(torch.cuda.is_available())"

# Option 2: Reduce model size and image size
# In train.py:
IMGSZ = 416       # Instead of 640
BATCH_SIZE = 4    # Instead of 16
EPOCHS = 20       # Train for fewer epochs first
MODEL = 'yolo11n.pt'  # Nano instead of medium

# Option 3: Use cloud GPU
# Google Colab: https://colab.research.google.com
# Kaggle: https://www.kaggle.com
```

---

### ❌ `Early stopping triggered at epoch 5`

**Cause:** Model not learning (validation loss not improving)

**Solutions:**

```bash
# Check data quality
# Are labels correct? Verify manual sample:
python -c "
from pathlib import Path
import cv2
import os

img_path = 'dataset/train/images/image_0.jpg'
label_path = img_path.replace('images', 'labels').replace('.jpg', '.txt')

img = cv2.imread(img_path)
print('Image shape:', img.shape)
print('Label file:', label_path)
print('Label exists:', os.path.exists(label_path))
"

# Increase patience (allow more epochs without improvement)
# In train.py, change:
# patience = 20  # Instead of 15

# Check if data.yaml classes are correct
cat dataset/data.yaml

# Ensure images are not corrupted
python verify_setup.py
```

---

### ❌ `KeyError: 'train'` or other data loading errors

**Cause:** data.yaml has wrong keys or format

**Solutions:**

```bash
# Check data.yaml format
cat dataset/data.yaml

# Should have exactly these keys:
# path: <path>
# train: train/images
# val: valid/images
# test: test/images    (optional)
# nc: 1
# names: ['empty']

# Fix if needed:
cat << 'EOF' > dataset/data.yaml
path: /path/to/dataset
train: train/images
val: valid/images
test: test/images
nc: 1
names: ['empty']
EOF
```

---

## Inference Issues

### ❌ `FileNotFoundError: Model not found at ...`

**Cause:** Model path wrong or model not trained yet

**Solutions:**

```bash
# Check if best.pt exists
find . -name "best.pt" -type f

# Update MODEL_PATH in infer.py with correct path:
MODEL_PATH = 'runs/detect/train/weights/best.pt'

# Or update to latest training run:
ls -lt runs/detect/*/weights/best.pt | head -1
```

---

### ❌ `File not found` during inference

**Cause:** SOURCE path doesn't exist

**Solutions:**

```bash
# Check if image/folder exists
ls -la dataset/test/images/

# Fix SOURCE in infer.py:
SOURCE = 'dataset/test/images'  # Folder with images
# or
SOURCE = 'dataset/test/images/image_0.jpg'  # Single image

# Verify path is correct
python -c "
from pathlib import Path
path = Path('dataset/test/images')
print('Exists:', path.exists())
print('Files:', list(path.glob('*'))[:5])
"
```

---

### ❌ `No detections` - all predictions empty

**Cause:** Confidence threshold too high or model not trained well

**Solutions:**

```bash
# Try lower confidence threshold
# In infer.py:
CONFIDENCE = 0.3  # Lower than default 0.5

# Verify model is trained
ls -la runs/detect/train/weights/best.pt

# Check if results exist
python infer.py
ls -la inference_results/

# If truly no detections:
# 1. Check if images are similar to training data
# 2. Retrain model with more diverse data (use augmentation)
# 3. Check if labels in training data are correct
```

---

## GPU Issues

### ❌ CUDA not recognized even though GPU exists

**Cause:** PyTorch installed without CUDA support

**Solutions:**

```bash
# Check current setup
python -c "
import torch
print('CUDA available:', torch.cuda.is_available())
print('PyTorch version:', torch.__version__)
print('CUDA version:', torch.version.cuda)
"

# Reinstall PyTorch with CUDA support
# First, remove old version
pip uninstall torch torchvision torchaudio -y

# Reinstall with CUDA
# For CUDA 11.8:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Verify
python -c "import torch; print('GPU:', torch.cuda.is_available())"
```

---

### ❌ `CUDA out of memory` repeatedly

**Cause:** GPU memory exhausted

**Solutions:**

```bash
# Reduce batch size aggressively
# In train.py:
BATCH_SIZE = 2

# Reduce image size
IMGSZ = 320

# Use smaller model
MODEL = 'yolo11n.pt'  # Nano version

# Clear GPU cache
python -c "
import torch
torch.cuda.empty_cache()
print('GPU cleared')
"

# Monitor GPU usage
watch -n 1 'nvidia-smi'  # Linux
```

---

### ❌ GPU slower than expected

**Cause:** GPU not being utilized properly

**Solutions:**

```bash
# Check if GPU is actually being used
python -c "
import torch
print('Using GPU:', torch.cuda.is_available())
print('Device:', torch.cuda.current_device())
print('Device name:', torch.cuda.get_device_name())
"

# In train.py, ensure DEVICE is set correctly:
DEVICE = 0  # Not 'cpu'

# Increase batch size (up to memory limit)
BATCH_SIZE = 32  # Or higher

# Monitor during training
nvidia-smi -l 1  # Update every 1 second
```

---

## Git & GitHub Issues

### ❌ `fatal: 'origin' does not appear to be a 'git' repository`

**Cause:** Git remote not configured

**Solutions:**

```bash
# Initialize git if needed
git init

# Add GitHub remote
git remote add origin https://github.com/username/Missing_Object_Detection.git

# Verify
git remote -v

# Now push
git push -u origin main
```

---

### ❌ Large files accidentally committed

**Cause:** .gitignore not configured before first commit

**Solutions:**

```bash
# View what's tracked
git ls-files | grep -E "(dataset|runs|\.pt)"

# Remove from git (but keep local files)
git rm --cached dataset/ runs/ *.pt
git rm --cached -r __pycache__

# Add to .gitignore
echo "dataset/" >> .gitignore
echo "runs/" >> .gitignore
echo "*.pt" >> .gitignore

# Commit
git add .gitignore
git commit -m "Stop tracking large files"

# For history cleanup (advanced):
# Use BFG Repo-Cleaner (removes from entire history)
```

---

## Performance Issues

### ⚠️ Very slow augmentation

**Cause:** Large dataset or slow disk

**Solutions:**

```bash
# Reduce augmentation factor
# In augment.py, when prompted:
# Enter: 2  (instead of 3 or 5)

# Use SSD if available (faster than HD)
# Move dataset to faster disk

# Skip augmentation for initial testing
# Just train on original data
python train.py  # Choose option 2
```

---

### ⚠️ Slow inference on CPU

**Cause:** CPU is slow for inference; normal behavior

**Solutions:**

```bash
# Reduce image size
# In infer.py:
IMGSZ = 416  # Usually set automatically

# Use GPU instead
DEVICE = 0

# Make one-off predictions faster
# (First prediction loads model, subsequent are faster)
```

---

### ⚠️ Large training output files

**Cause:** Storing all training runs

**Solutions:**

```bash
# Clean up old runs
rm -rf runs/detect/train1 runs/detect/train2

# Keep only best runs
keep runs/detect/train  # Latest best

# Compress old results
tar -czf training_archive.tar.gz runs/
rm -rf runs/
```

---

## System-Specific Issues

### macOS specific

**Homebrew Python vs System Python:**
```bash
# Use Homebrew Python (recommended)
/usr/local/bin/python3
/usr/local/bin/pip3

# Or use pyenv for version management
brew install pyenv
pyenv install 3.10.0
```

**M1/M2/M3 Mac GPU:**
```bash
# Use CPU-only version (Metal support not mature yet)
pip install torch torchvision torchaudio

# Or use native Apple Silicon
# PyTorch now has native support:
pip install torch torchvision torchaudio
```

---

### Windows specific

**CUDA Setup for Windows:**
```bash
# Install NVIDIA GPU Driver
# Go to: https://www.nvidia.com/Download/driverDetails.aspx

# Install NVIDIA CUDA Toolkit
# Go to: https://developer.nvidia.com/cuda-toolkit

# Install cuDNN
# Go to: https://developer.nvidia.com/cudnn

# Then install PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

---

### Linux specific

**NVIDIA Driver Setup:**
```bash
# Check GPU
lspci | grep -i nvidia

# Install driver
ubuntu-drivers devices
sudo apt install nvidia-driver-535  # Version may vary

# Install CUDA Toolkit
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-ubuntu2204.pin
sudo mv cuda-ubuntu2204.pin /etc/apt/preferences.d/cuda-repository-pin-500
sudo apt-key adv --fetch-keys https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/3bf863cc.pub
sudo apt-add-repository "deb https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/ /"
sudo apt-get update
sudo apt-get -y install cuda
```

---

## Getting Help

If your issue isn't here:

1. **Check the logs carefully** - error messages usually indicate the problem
2. **Run `verify_setup.py`** - checks all configurations
3. **Search GitHub Issues** - your problem might be already solved
4. **Check Ultralytics docs** - https://docs.ultralytics.com

---

## Common Error Codes

| Error Code | Meaning | Check |
|-----------|---------|-------|
| 1 | General error | Check all printed messages |
| 137 | Out of memory | Reduce batch size or image size |
| 139 | Segmentation fault | GPU driver issue or corrupted data |
| FileNotFoundError | File not found | Check paths and verify file exists |
| ImportError | Module not found | Install missing package |
| RuntimeError: CUDA | GPU issue | Check GPU, reinstall PyTorch |

---

## Getting Better Help

Include this information when asking for help:

```bash
# System info
python -c "
import sys, platform
print('OS:', sys.platform)
print('Python:', sys.version)
"

# CUDA info
python -c "
import torch
print('CUDA:', torch.cuda.is_available())
print('CUDA Version:', torch.version.cuda)
"

# Installed packages
pip list | grep -E "(ultralytics|opencv|torch|albumentations)"

# Error message (full traceback)
```

---

**Still stuck? Check QUICKSTART.md for basic setup or read the full README.md for detailed documentation.**
