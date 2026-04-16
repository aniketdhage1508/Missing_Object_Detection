# ⚡ Quick Start Guide - Missing Object Detection

Get up and running in **5 minutes**

---

## 🎯 Prerequisites

- Python 3.8 or higher
- ~2 GB disk space (minimum)
- (Optional) NVIDIA GPU with CUDA for faster training

---

## 🚀 Step-by-Step Setup

### 1️⃣ **Clone Repository** (1 minute)

```bash
git clone https://github.com/your-username/Missing_Object_Detection.git
cd Missing_Object_Detection
```

### 2️⃣ **Create Virtual Environment** (1 minute)

```bash
# Create environment
python -m venv venv

# Activate it
# macOS/Linux:
source venv/bin/activate

# Windows (PowerShell):
venv\Scripts\Activate.ps1

# Windows (Command Prompt):
venv\Scripts\activate.bat
```

**✅ Check:** You should see `(venv)` at start of terminal line

### 3️⃣ **Install Dependencies** (2 minutes)

```bash
pip install -r requirements.txt
```

**⏱️ This may take 1-2 minutes depending on internet speed**

### 4️⃣ **Download Dataset** (depends on connection)

**Option A: Manual Download**

1. Go to: https://universe.roboflow.com/dsjourney/empty-spaces-detection-in-shelf-data
2. Click "Download"
3. Select **YOLO format**
4. Download the ZIP file
5. Extract to `dataset/` folder:
   ```bash
   unzip <downloaded-file>.zip -d dataset/
   ```

**Option B: Using Script** (if Roboflow API key available)
```bash
# Will be added soon - check README for instructions
```

**✅ Verify:** Run this to check dataset structure
```bash
ls dataset/train/images | head -3    # Should show image files
ls dataset/train/labels | head -3    # Should show .txt label files
```

### 5️⃣ **Run a Quick Test** (1 minute)

```bash
# Check if everything works
python -c "from ultralytics import YOLO; print('✅ YOLO loaded successfully')"
python -c "import cv2; print('✅ OpenCV loaded successfully')"
python -c "import albumentations; print('✅ Albumentations loaded successfully')"
```

---

## 📊 Run The Pipeline

### Full Training (with augmentation)

```bash
# Step 1: Augment data (creates 3x more training samples)
python augment.py
# → When prompted, enter: 3 (for 3x augmentation)

# Step 2: Train model
python train.py
# → When prompted, enter: 1 (for augmented dataset)

# Step 3: Run inference to test
python infer.py
```

**⏱️ Estimated time:**
- Augmentation: 5-15 minutes (depending on dataset size)
- Training: 10-30 minutes (CPU) or 2-5 minutes (GPU)
- Inference: 1-2 minutes

### Fast Training (original data only)

```bash
# Skip augmentation, train directly
python train.py
# → When prompted, enter: 2 (for original dataset)
```

**⏱️ Faster but possibly lower accuracy**

---

## 🔍 View Results

### After Training

```bash
# Open training results
open runs/detect/train/  # macOS
xdg-open runs/detect/train/  # Linux
start runs/detect/train/  # Windows
```

Look for:
- `results.png` - Training metrics graphs
- `weights/best.pt` - Best trained model
- `confusion_matrix.png` - Prediction distribution

### After Inference

```bash
open inference_results/  # macOS
xdg-open inference_results/  # Linux
start inference_results/  # Windows
```

Shows detected objects with bounding boxes and confidence scores.

---

## 🆘 Quick Troubleshooting

| Problem | Fix |
|---------|-----|
| `ModuleNotFoundError: No module named 'ultralytics'` | Run `pip install -r requirements.txt` |
| `FileNotFoundError: dataset not found` | Ensure dataset is extracted to `dataset/` folder |
| `GPU not recognized` | Reinstall PyTorch: `pip install torch --upgrade` |
| `Not enough GPU memory` | Reduce `BATCH_SIZE` in `train.py` to 8 or 4 |
| `Very slow training on CPU` | Reduce `IMGSZ` to 416 in `train.py` |
| ModuleNotFoundError on Windows | Try using `python` instead of `python3` |

**Still stuck?** Check the full README.md for detailed troubleshooting.

---

## 📁 What Each Script Does

| Script | Purpose | Command |
|--------|---------|---------|
| `augment.py` | Create more training data | `python augment.py` |
| `train.py` | Train the YOLOv11 model | `python train.py` |
| `infer.py` | Detect objects in images | `python infer.py` |
| `utils.py` | Helper functions (don't run directly) | - |

---

## ⚙️ Configuration

Most things work out of the box, but you can customize:

### Training - Edit `train.py`

```python
DEVICE = 'cpu'          # Change to 0 for GPU
EPOCHS = 50             # Number of training epochs
BATCH_SIZE = 16         # Images per batch
IMGSZ = 640             # Input image size
MODEL = 'yolo11m.pt'    # Model size (n=nano, s=small, m=medium)
```

### Inference - Edit `infer.py`

```python
MODEL_PATH = 'runs/detect/train/weights/best.pt'  # Path to trained model
SOURCE = 'dataset/test/images'                     # Images to detect in
CONFIDENCE = 0.5                                   # Detection threshold
DEVICE = 'cpu'                                     # 'cpu' or 0 for GPU
```

### Augmentation - Edit `augment.py`

```python
aug_multiplier = 3      # How many copies per original (1-10)
```

---

## 💡 Pro Tips

✅ **Use GPU training** - It's 100x faster than CPU
```bash
# In train.py, change:
DEVICE = 0  # Use first GPU
```

✅ **Use augmented data** - Improves accuracy by 10-15%
```bash
python augment.py    # Create augmented data first
python train.py      # Choose option 1 for augmented
```

✅ **Monitor training live**
```bash
# In another terminal:
tensorboard --logdir runs/detect
# Then open http://localhost:6006 in browser
```

✅ **Save disk space** - Remove old training runs
```bash
rm -rf runs/detect/train1  runs/detect/train2  # Keep only best
```

---

## 🐙 Before Pushing to GitHub

1. ✅ **Activate virtual environment**
   ```bash
   source venv/bin/activate
   ```

2. ✅ **Verify .gitignore works**
   ```bash
   git status  # Should NOT show dataset/, runs/, venv/
   ```

3. ✅ **Commit your code**
   ```bash
   git add *.py requirements.txt README.md
   git commit -m "Initial commit: YOLOv11 detection project"
   git push origin main
   ```

4. ✅ **Upload dataset to cloud** (don't push to GitHub)
   - Google Drive
   - OneDrive
   - AWS S3
   - Kaggle

**See `GITHUB_SETUP.md` for detailed Git instructions**

---

## 📚 Next Steps

After this quick start:

1. **Read full README.md** for detailed documentation
2. **Check training_guide.txt** to understand metrics
3. **Read GITHUB_SETUP.md** for Git LFS and collaboration
4. **Experiment with parameters** in train.py to improve accuracy
5. **Share your model** - Upload weights to cloud storage

---

## 🎓 Learning Resources

- [YOLOv11 Official Docs](https://docs.ultralytics.com/models/yolov11/)
- [Object Detection Basics](https://docs.ultralytics.com/guides/)
- [Roboflow Dataset](https://universe.roboflow.com/dsjourney/empty-spaces-detection-in-shelf-data)

---

## ✨ Common Commands Quick Reference

```bash
# Environment
source venv/bin/activate              # Activate virtual env
deactivate                            # Deactivate virtual env

# Dependencies
pip install -r requirements.txt       # Install all packages
pip list                             # Show installed packages
pip install --upgrade ultralytics    # Update YOLO library

# Running scripts
python augment.py                    # Augment dataset
python train.py                      # Train model
python infer.py                      # Run inference

# Check status
git status                           # See uncommitted changes
git log --oneline                    # See commit history
ls -lah runs/                       # See training outputs

# Git operations
git add .                           # Stage changes
git commit -m "message"             # Commit changes
git push origin main                # Push to GitHub
```

---

## 🎉 You're Ready!

You should now be able to:
- ✅ Run augmentation
- ✅ Train the model
- ✅ Make predictions on new images
- ✅ Push code to GitHub (without large files)

**Happy training! 🚀**
