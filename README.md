# Missing Object Detection (Empty Shelf Detection)

A comprehensive project for detecting missing objects on shelves using **Ultralytics YOLOv11**. This repository includes data augmentation, model training, and inference pipelines optimized for shelf detection tasks.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- (Optional) GPU with CUDA for faster training

### 1. Clone and Setup Environment

```bash
# Clone the repository
git clone <your-repo-url>
cd Missing_Object_Detection

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Download Dataset

Download the dataset from [Roboflow](https://universe.roboflow.com/dsjourney/empty-spaces-detection-in-shelf-data):

1. Go to the link above
2. Click "Download" and select YOLO format
3. Extract the dataset:
   ```bash
   # Create dataset folder and extract
   mkdir -p dataset
   # Extract downloaded zip file into the dataset folder
   ```

4. Verify structure:
   ```
   dataset/
   ├── train/
   │   ├── images/
   │   └── labels/
   ├── valid/
   │   ├── images/
   │   └── labels/
   ├── test/
   │   ├── images/
   │   └── labels/
   └── data.yaml
   ```

### 4. Run Complete Workflow

#### Option A: Using Augmented Data (Recommended)
```bash
# Step 1: Augment dataset (creates 3x more training samples)
python augment.py

# Step 2: Train model
python train.py

# Step 3: Run inference
python infer.py
```

#### Option B: Using Original Data (Faster Training)
```bash
# Train directly without augmentation
python train.py

# Run inference
python infer.py
```

---

## 📊 Detailed Usage

### Data Augmentation

```bash
python augment.py
```

**What it does:**
- Creates augmented versions of original images (default: 3x per image)
- Applies transformations: flip, rotation, brightness/contrast, blur, noise shifts
- Saves augmented dataset to `dataset_augmented/`
- Preserves YOLO label format for training

**Configuration:**
- During execution, enter augmentation factor (1-10)
- Default is 3 (produces 1 original + 2 augmented versions per image)

---

### Model Training

```bash
python train.py
```

**What it does:**
- Loads YOLOv11 pretrained model (nano, small, or medium)
- Lets you choose between original or augmented dataset
- Trains for up to 50 epochs with early stopping
- Saves best model to `runs/detect/`

**Configuration options in `train.py`:**
- `DEVICE`: 'cpu' or 0 (for GPU)
- `EPOCHS`: Number of training epochs (default: 50)
- `BATCH_SIZE`: Images per iteration (default: 16 for GPU, 4 for CPU)
- `IMGSZ`: Input image size (default: 640)
- `MODEL`: Nano, small, or medium variant

**Training tips:**
- GPU training is faster (~1000x) than CPU
- Augmented data improves accuracy by 10-15%
- Early stopping prevents overfitting (stops if validation loss doesn't improve for 15 epochs)

---

### Running Inference

```bash
python infer.py
```

**Configuration in `infer.py`:**
```python
MODEL_PATH = 'runs/detect/runs_aug_3_model_m/detect/train/weights/best.pt'
SOURCE = 'dataset/test/images'  # Can be image path or folder
CONFIDENCE = 0.5                # Detection threshold (0.0-1.0)
IOU_THRESHOLD = 0.45            # Non-Maximum Suppression threshold
DEVICE = 'cpu'                  # 'cpu' or 0 for GPU
SAVE_DIR = 'inference_results'  # Output folder
```

**Examples:**

```bash
# Edit infer.py, then run:
python infer.py

# Or use command line (modify as needed):
# Single image inference on different model:
# MODEL_PATH = 'path/to/weights/best.pt'
# SOURCE = 'path/to/image.jpg'
```

---

## 📁 Project Structure

```
Missing_Object_Detection/
├── augment.py           # Data augmentation script
├── train.py             # Model training script
├── infer.py             # Inference/detection script
├── utils.py             # Utility functions
├── requirements.txt     # Dependencies
├── data.yaml            # Dataset configuration
├── README.md            # This file
├── training_guide.txt   # Detailed training metrics explanation
├── venv/                # Virtual environment (in .gitignore)
├── dataset/             # Original dataset (in .gitignore)
│   ├── train/
│   ├── valid/
│   └── test/
├── dataset_augmented/   # Augmented dataset (in .gitignore)
├── runs/                # Training results (in .gitignore)
├── inference_results/   # Inference outputs (in .gitignore)
└── training_plots/      # Training visualizations (in .gitignore)
```

---

## ⚙️ GPU Setup (Optional)

### For NVIDIA GPUs:
```bash
# Install CUDA-enabled PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Then reinstall ultralytics to recognize GPU
pip install --upgrade ultralytics
```

### Check GPU availability:
```bash
python -c "import torch; print(f'GPU available: {torch.cuda.is_available()}')"
```

### In scripts, set:
```python
DEVICE = 0  # Use GPU
```

---

## 📈 Monitoring Training

Training output includes:
- **Epoch progress**: Shows current epoch and total epochs
- **Loss metrics**: Training and validation loss should decrease
- **mAP scores**: Mean Average Precision at different IoU thresholds
- **Precision/Recall**: True positives vs false positives

See `training_guide.txt` for detailed metric explanations.

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError` | Activate virtual environment: `source venv/bin/activate` |
| Dataset not found | Download from Roboflow and extract to `dataset/` folder |
| Out of memory on GPU | Reduce `BATCH_SIZE` in train.py (try 8 or 4) |
| Slow training on CPU | Reduce `IMGSZ` to 416 or use smaller model (nano instead of medium) |
| Model not learning | Check data labels are correct; ensure training data is in `dataset/train/` |
| Inference crashes | Verify `MODEL_PATH` points to existing model weights file |
| CUDA not recognized | Reinstall PyTorch with proper CUDA version (see GPU Setup section) |

---

## 🐙 GitHub and Large Files

### Files NOT pushed to GitHub:

These are configured in `.gitignore`:

```
# Virtual Environment
venv/
__pycache__/
*.pyc

# Datasets (too large)
dataset/
dataset_augmented/

# Training outputs (large model files)
runs/
inference_results/
training_plots/

# Cache
.pytest_cache/
*.egg-info/
```

### How to manage large files:

**Option 1: Use Git LFS (Large File Storage)**
```bash
# Install Git LFS (macOS with Homebrew)
brew install git-lfs
git lfs install

# Track large files
git lfs track "*.pt"           # Model files
git lfs track "runs/**"        # Training outputs
git lfs track "dataset/**"     # Datasets
```

**Option 2: Use .gitignore (Recommended for datasets)**

Already configured in this repo. Large files won't be tracked.

### Sharing datasets and models differently:

1. **Small datasets**: Upload to cloud storage (Google Drive, OneDrive, Dropbox)
2. **Model weights**: Use Git LFS or upload to cloud
3. **Share download links** in documentation or team chat

Example in project docs:
```
Dataset download link: https://drive.google.com/...
Trained model: https://drive.google.com/...
```

---

## 📚 Key Parameters Explained

### Augmentation Parameters
- **Horizontal Flip**: Random horizontal flips (p=0.5 = 50% chance)
- **Rotation**: ±15 degree rotations
- **Brightness/Contrast**: ±20% random adjustments
- **Blur & Noise**: Simulates real-world camera imperfections

### Training Parameters
| Parameter | Default (GPU) | Purpose |
|-----------|---------------|---------|
| `epochs` | 50 | Total training passes through data |
| `batch_size` | 16 | Images processed per iteration |
| `imgsz` | 640 | Input image size (pixels) |
| `patience` | 15 | Early stopping: stop if no improvement for N epochs |
| `device` | 0 | GPU device (0=first GPU; 'cpu'=CPU) |

### Inference Parameters
| Parameter | Default | Range | Purpose |
|-----------|---------|-------|---------|
| `conf` | 0.5 | 0.0-1.0 | Confidence threshold (higher = stricter) |
| `iou` | 0.45 | 0.0-1.0 | NMS threshold (overlapping detections) |

---

## 🎯 YOLOv11 Advantages

- **Higher Accuracy**: Improved mAP scores (~3-5% better than YOLOv8)
- **Faster Inference**: Reduced latency for real-time detection
- **Better Small Object Detection**: Ideal for shelf items
- **Training Stability**: Improved convergence and fewer overfitting issues
- **Pretrained Weights**: Faster training convergence

---

## 📖 Additional Resources

- [Ultralytics YOLOv11 Documentation](https://docs.ultralytics.com/models/yolov11/)
- [Roboflow Dataset](https://universe.roboflow.com/dsjourney/empty-spaces-detection-in-shelf-data)
- [YOLO Object Detection Guide](https://docs.ultralytics.com/guides/)
- [Albumentations Documentation](https://albumentations.ai/) (augmentation library)

---

## 📝 Notes

- Always activate virtual environment before running scripts
- Ensure dataset is downloaded before training
- GPU training recommended for faster results (~100x faster than CPU)
- Check `training_guide.txt` for understanding training metrics
- Augmented data typically improves model accuracy by 10-15%

---

## ✅ Verification Checklist

Before pushing to GitHub, ensure:
- [ ] Virtual environment created and activated
- [ ] `requirements.txt` installed successfully
- [ ] Dataset downloaded to `dataset/` folder
- [ ] `.gitignore` is configured (prevents large files)
- [ ] `.git/config` LFS is set up (if using `git lfs`)
- [ ] Training scripts run without errors
- [ ] Inference produces visual results with bounding boxes