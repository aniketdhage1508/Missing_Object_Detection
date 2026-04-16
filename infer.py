from ultralytics import YOLO
import os

# ============================================================================
# 🔧 CONFIGURATION - Edit these variables to change inference behavior
# ============================================================================

# Path to trained model
MODEL_PATH = 'runs/detect/runs_aug_3_model_m/detect/train/weights/best.pt'

# Path to image or folder with images to run inference on
SOURCE = 'dataset/test/images'

# Confidence threshold (0.0-1.0): only detect objects with confidence above this
CONFIDENCE = 0.5

# IOU threshold for NMS (Non-Maximum Suppression): remove overlapping detections
IOU_THRESHOLD = 0.45

# Device: 'cpu' for CPU, 0 for GPU (if available)
DEVICE = 'cpu'

# Directory to save results
SAVE_DIR = 'inference_results'

# ============================================================================

def main():
    # Check if model exists
    if not os.path.exists(MODEL_PATH):
        print(f"❌ Error: Model not found at {MODEL_PATH}")
        print("Please train the model first using: python train.py")
        exit(1)
    
    # Check if source exists
    if not os.path.exists(SOURCE):
        print(f"❌ Error: Source not found at {SOURCE}")
        print(f"Please provide a valid image path or folder path")
        exit(1)
    
    # Load YOLOv11 model
    print(f"\n🔄 Loading model from {MODEL_PATH}...")
    model = YOLO(MODEL_PATH)
    
    # Run inference
    print(f"🚀 Running inference on {SOURCE}...")
    print(f"   Confidence: {CONFIDENCE}, IOU: {IOU_THRESHOLD}\n")
    
    results = model.predict(
        source=SOURCE,
        conf=CONFIDENCE,
        iou=IOU_THRESHOLD,
        device=DEVICE,
        save=True,
        save_dir=SAVE_DIR,
        show_labels=True,
        show_conf=True,
        verbose=True
    )
    
    print(f"\n✅ Inference completed!")
    print(f"📁 Results saved to: {os.path.abspath(SAVE_DIR)}")
    
    # Print summary
    print("\n📊 Detection Summary:")
    print("-" * 80)
    total_detections = 0
    for result in results:
        if result.boxes is not None:
            num_detections = len(result.boxes)
            total_detections += num_detections
            print(f"  {os.path.basename(result.path)}: {num_detections} object(s)")
    
    print("-" * 80)
    print(f"Total detections: {total_detections}\n")

if __name__ == '__main__':
    main()