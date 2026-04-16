from ultralytics import YOLO
from utils import create_data_yaml, load_classes
import os
import subprocess
import torch
import matplotlib.pyplot as plt
from pathlib import Path
import json

print("\n" + "="*80)
print("🎯 YOLO11 Missing Object Detection - Training Pipeline".center(80))
print("="*80 + "\n")

# Check if dataset exists
if not os.path.exists('dataset'):
    print("❌ Error: Dataset not found.")
    print("Please download from: https://universe.roboflow.com/dsjourney/empty-spaces-detection-in-shelf-data")
    exit(1)

# Dataset selection
print("📊 Dataset Selection")
print("-" * 80)
print("1. Use AUGMENTED dataset (5x larger, better accuracy, slower training)")
print("2. Use ORIGINAL dataset (faster training, less data)\n")
while True:
    choice = input("Select dataset (1 or 2): ").strip()
    if choice in ['1', '2']:
        use_augmented = choice == '1'
        break
    print("⚠️  Invalid choice. Please enter 1 or 2.")

dataset_path = 'dataset_augmented' if use_augmented else 'dataset'
dataset_type = 'AUGMENTED' if use_augmented else 'ORIGINAL'

print(f"\n✅ Using {dataset_type} dataset: {dataset_path}\n")

# Handle augmentation if needed
if use_augmented and not os.path.exists('dataset_augmented/train/images'):
    print("⏳ Augmented dataset not found. Running augmentation...")
    result = subprocess.run(['python', 'augment.py'], capture_output=True, text=True)
    if result.returncode != 0:
        print("❌ Augmentation failed:")
        print(result.stderr)
        exit(1)
    print("✅ Augmentation completed.\n")

# Create/recreate data.yaml (always regenerate to ensure correct paths)
if os.path.exists('data.yaml'):
    os.remove('data.yaml')
classes = load_classes('dataset')
create_data_yaml(dataset_path, classes)
print(f"✅ Generated data.yaml with {len(classes)} classes: {classes}\n")

# Auto-detect device
device = 0 if torch.cuda.is_available() else 'cpu'
device_type = 'GPU (Fast)' if device == 0 else 'CPU (Slower)'
print(f"💻 Computing Device: {device_type}\n")

# Optimize parameters based on device and dataset
if device == 'cpu':
    imgsz = 416  # Smaller for CPU
    epochs = 30  # Increased for better convergence
    amp = False
    batch_size = 8  # Larger batch size for better gradient estimates on CPU
else:
    imgsz = 640
    epochs = 50
    amp = True
    batch_size = 32  # Larger batch size for better gradient estimates on CPU

print("⚙️  Training Configuration")
print("-" * 80)
print(f"Image Size:     {imgsz}px (smaller = faster, less accurate)")
print(f"Batch Size:     {batch_size} (larger = better quality, uses more memory)")
print(f"Epochs:         {epochs} (full passes through dataset)")
print(f"Mixed Precision: {amp} (faster training on capable hardware)")
print(f"Dataset Type:   {dataset_type}\n")

# Load model
print("🔄 Loading YOLOv11 Nano model...")
model = YOLO('yolo11m.pt')

# Train with optimized parameters
print("\n" + "="*80)
print("🚀 Starting Training...".center(80))
print("="*80 + "\n")

results = model.train(
    data='data.yaml',
    epochs=epochs,
    imgsz=imgsz,
    batch=batch_size,
    patience=10,
    device=device,
    optimizer='SGD',
    lr0=0.001,
    lrf=0.0001,
    momentum=0.937,
    weight_decay=0.0005,
    warmup_epochs=5.0,
    warmup_momentum=0.8,
    warmup_bias_lr=0.1,
    box=7.5,
    cls=0.5,
    dfl=1.5,
    iou=0.7,
    hsv_h=0.015,
    hsv_s=0.7,
    hsv_v=0.4,
    fliplr=0.5,
    flipud=0.0,
    mosaic=1.0,
    mixup=0.1,
    copy_paste=0.0,
    translate=0.1,
    scale=0.5,
    shear=0.0,
    perspective=0.0,
    erasing=0.4,
    close_mosaic=10,
    save=True,
    save_period=-1,
    cache=True,
    amp=amp,
    project='runs/detect',
    name='train',
    exist_ok=True,
    pretrained=True,
    verbose=True,
    plots=True
)

print("\n" + "="*80)
print("✅ Training Completed Successfully!".center(80))
print("="*80)

# Print key metrics
print("\n📈 Training Results Summary:")
print("-" * 80)
save_dir = Path(results.save_dir)
print(f"Save Directory: {save_dir}")
print(f"Best Model:    {save_dir}/weights/best.pt")
print(f"Last Model:    {save_dir}/weights/last.pt")

# Generate and save individual plots
print("\n📊 Generating Training Plots...")
print("-" * 80)

plots_dir = Path('training_plots')
plots_dir.mkdir(exist_ok=True)

# Read results file if available
results_csv = save_dir / 'results.csv'
if results_csv.exists():
    import pandas as pd
    df = pd.read_csv(results_csv)
    
    # Plot 1: Loss curves
    fig, ax = plt.subplots(figsize=(12, 6))
    if 'train/loss' in df.columns:
        ax.plot(df['epoch'], df['train/loss'], label='Train Loss', marker='o', linewidth=2)
    if 'val/loss' in df.columns:
        ax.plot(df['epoch'], df['val/loss'], label='Val Loss', marker='s', linewidth=2)
    ax.set_xlabel('Epoch', fontsize=12)
    ax.set_ylabel('Loss', fontsize=12)
    ax.set_title('Training and Validation Loss', fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(plots_dir / 'loss_curves.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Saved: loss_curves.png")
    
    # Plot 2: mAP curves
    fig, ax = plt.subplots(figsize=(12, 6))
    if 'metrics/mAP50' in df.columns:
        ax.plot(df['epoch'], df['metrics/mAP50'], label='mAP@50', marker='o', linewidth=2)
    if 'metrics/mAP50-95' in df.columns:
        ax.plot(df['epoch'], df['metrics/mAP50-95'], label='mAP@50-95', marker='s', linewidth=2)
    ax.set_xlabel('Epoch', fontsize=12)
    ax.set_ylabel('mAP Score', fontsize=12)
    ax.set_title('Mean Average Precision (mAP)', fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(plots_dir / 'map_scores.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Saved: map_scores.png")
    
    # Plot 3: Precision & Recall
    fig, ax = plt.subplots(figsize=(12, 6))
    if 'metrics/precision' in df.columns:
        ax.plot(df['epoch'], df['metrics/precision'], label='Precision', marker='o', linewidth=2)
    if 'metrics/recall' in df.columns:
        ax.plot(df['epoch'], df['metrics/recall'], label='Recall', marker='s', linewidth=2)
    ax.set_xlabel('Epoch', fontsize=12)
    ax.set_ylabel('Score', fontsize=12)
    ax.set_title('Precision and Recall', fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    ax.set_ylim([0, 1])
    plt.tight_layout()
    plt.savefig(plots_dir / 'precision_recall.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Saved: precision_recall.png")
    
    # Plot 4: Box Loss vs Cls Loss
    fig, ax = plt.subplots(figsize=(12, 6))
    if 'train/box_loss' in df.columns:
        ax.plot(df['epoch'], df['train/box_loss'], label='Box Loss', marker='o', linewidth=2)
    if 'train/cls_loss' in df.columns:
        ax.plot(df['epoch'], df['train/cls_loss'], label='Class Loss', marker='s', linewidth=2)
    ax.set_xlabel('Epoch', fontsize=12)
    ax.set_ylabel('Loss', fontsize=12)
    ax.set_title('Bounding Box Loss vs Classification Loss', fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(plots_dir / 'loss_components.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Saved: loss_components.png")

# Copy confusion matrix if available
confusion_matrix_path = save_dir / 'confusion_matrix.png'
if confusion_matrix_path.exists():
    import shutil
    shutil.copy(confusion_matrix_path, plots_dir / 'confusion_matrix.png')
    print("✅ Saved: confusion_matrix.png")

print(f"\n🎨 All plots saved to: {plots_dir}\n")

# Create training guide
guide_content = """
╔════════════════════════════════════════════════════════════════════════════════╗
║        TRAINING LOGS EXPLANATION & PARAMETER GUIDE FOR YOLOv11                 ║
╚════════════════════════════════════════════════════════════════════════════════╝

📋 UNDERSTANDING TRAINING LOGS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Each epoch shows:
  • train/loss:     Loss on training data (should DECREASE over epochs)
  • val/loss:       Loss on validation data (should DECREASE)
  • metrics/mAP50:  Mean Average Precision @ 50% IoU (should INCREASE)
  • metrics/mAP50-95: mAP across IoU range 0.5-0.95 (most important)
  • metrics/precision: True positives / (True positives + False positives)
  • metrics/recall: True positives / (True positives + False negatives)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ SIGNS OF GOOD TRAINING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. LOSS DECREASES:
   - train/loss starts high, gradually decreases
   - val/loss follows similar trend
   - Cross-entropy loss typically ranges 0.1-3.0

2. mAP INCREASES:
   - metrics/mAP50-95 should increase toward 0.5-0.9
   - Higher is better (0.9+ is excellent for this task)
   - Even small increases per epoch indicate learning

3. PRECISION & RECALL BALANCE:
   - Both metrics should increase (or stay high)
   - Ideal: Precision > 0.8, Recall > 0.7
   - High precision = fewer false positives
   - High recall = catches more objects

4. VALIDATION PERFORMANCE:
   - val/loss stays close to train/loss (not too far above)
   - Large gap = overfitting (model memorizes training data)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️  SIGNS OF PROBLEMS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. LOSS NOT DECREASING:
   - Problem: Learning rate too low or data quality issues
   - Solution: Check data > Increase epochs > Adjust learning rate

2. val/loss >> train/loss (Wide gap):
   - Problem: Overfitting (learning noise, not patterns)
   - Solution: Use augmentation > Reduce model complexity > Add dropout

3. mAP Not Increasing:
   - Problem: Model not learning
   - Solution: Check data format > Check if classes are correct > More epochs

4. Sudden Spike in Loss:
   - Problem: Learning rate too high
   - Solution: Reduce lr0 to 0.005 and retrain

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎛️  KEY PARAMETERS EXPLAINED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PARAMETER          CURRENT VALUE    TYPICAL RANGE    EXPLANATION
─────────────────────────────────────────────────────────────────────────────────

imgsz              416 (CPU)        320-640         Input image size. Smaller = 
                   640 (GPU)                         faster but less accurate.

batch              4-16             1-128           Images per iteration. Larger
                                                    = better quality, more memory.

epochs             30 (CPU)         10-100          Full passes through data.
                   50 (GPU)                         More = better, slower.

patience           10               5-20            Early stopping: stop if val_loss
                                                    doesn't improve for N epochs.

lr0                0.01             0.001-0.1       Initial learning rate. Controls
                                                    how much weights change.

momentum           0.937            0.7-0.99        Smooths learning direction.
                                                    Higher = more stable.

weight_decay       0.0005           0.0-0.001       L2 regularization (prevents
                                                    overfitting).

warmup_epochs      2-3              1-5             Gradually increase learning
                                                    rate to avoid instability.

box                7.5              5.0-10.0        Weight for bounding box loss.
                                                    Higher = focus on locations.

cls                0.5              0.3-1.0         Weight for classification loss.
                                                    Higher = focus on class labels.

mosaic             1.0              0.0-1.0         Mosaic augmentation probability.
                                                    Improves detection of difficult
                                                    objects.

mixup              0.0              0.0-1.0         Blend random images. Good for
                                                    regularization (disabled by
                                                    default).

fliplr             0.5              0.0-1.0         Random left-right flip prob.
                                                    Good for shelf detection.

hsv_h/s/v          0.015/0.7/0.4    Varies          Hue/Saturation/Value shifts.
                                                    Helps with lighting variation.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 EXPECTED PERFORMANCE METRICS FOR THIS TASK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Metric              Poor (<)       Good (>)       Excellent (>)
────────────────────────────────────────────────────────────────
mAP@50-95           0.3            0.5            0.7
Precision           0.5            0.75           0.85
Recall              0.5            0.75           0.85
train/loss          5.0            1.0            0.5
val/loss            5.0            1.0            0.5

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 IMPROVING TRAINING PERFORMANCE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. BETTER DATA:
   ✓ Use augmented dataset (5x more images)
   ✓ Ensure labels are accurate
   ✓ Balance classes (equal samples per class)
   ✓ Increase dataset diversity

2. LARGER MODEL:
   ✓ Switch from nano (11M params) → small (25M) → medium (75M)
   ✓ Larger models = better accuracy but slower training

3. BETTER HYPERPARAMETERS:
   ✓ Increase epochs (50→100)
   ✓ Decrease learning rate (lr0=0.001)
   ✓ Increase image size (416→512 or 640)
   ✓ Use higher batch size if GPU allows

4. AUGMENTATION:
   ✓ Already enabled with albumentations in augment.py
   ✓ Mosaic, mixup, color augmentation help

5. TRAINING TRICKS:
   ✓ Train longer (set patience higher)
   ✓ Use GPU instead of CPU (100x faster)
   ✓ Fine-tune from better pretrained weights

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📈 LOSS COMPONENTS BREAKDOWN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

YOLOv11 loss = box_loss + cls_loss + dfl_loss

• box_loss:    Bounding box position/size accuracy (L2/Giou)
               - Should decrease from ~10 to ~0.5
               - Controls WHERE objects are detected

• cls_loss:    Classification accuracy (confidence for each class)
               - Should decrease from ~5 to ~0.1
               - Controls WHAT class is detected

• dfl_loss:    Distribution focal loss (corner/edge accuracy)
               - Modern YOLO uses this for better precision
               - Typically ~0.3-1.0

If box_loss >> cls_loss: Model struggles with localization
If cls_loss >> box_loss: Model struggles with classification

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 NEXT STEPS AFTER TRAINING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. EVALUATE ON TEST SET:
   python infer.py --source dataset/test/images

2. CHECK PREDICTIONS:
   - Look at results in runs/detect/train/val_batch*.jpg
   - Verify bounding boxes are reasonable
   - Check for false positives/negatives

3. IF PERFORMANCE IS LOW:
   - Train with larger model (nano → small)
   - Train more epochs
   - Use augmented dataset
   - Improve data quality/labeling

4. IF PERFORMANCE IS GOOD:
   - Use best.pt for inference
   - Fine-tune on domain-specific data
   - Deploy to production

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

For more info: https://docs.ultralytics.com/modes/train/
"""

with open('training_guide.txt', 'w') as f:
    f.write(guide_content)

print("📄 Training guide saved to: training_guide.txt\n")
print("=" * 80)
print("✨ Training pipeline complete! Check plots in 'training_plots' folder.")
print("=" * 80 + "\n")