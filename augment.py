import os
import shutil
import albumentations as A
from albumentations import BboxParams
from utils import augment_image, load_classes

print("Starting dataset augmentation for YOLOv11...")

# Ask user for augmentation factor
print("\n" + "="*80)
print("🔧 Augmentation Configuration".center(80))
print("="*80 + "\n")
print("How many augmented images should be created per original image?")
print("(1 = no augmentation, 2 = 1 copy per original, 3 = 2 copies per original, etc.)\n")
while True:
    try:
        aug_multiplier = int(input("Enter augmentation factor (1-10, default=3): ").strip() or "3")
        if 1 <= aug_multiplier <= 10:
            break
        print("⚠️  Please enter a number between 1 and 10.")
    except ValueError:
        print("⚠️  Invalid input. Please enter a number.")

augmentations_per_image = max(0, aug_multiplier - 1)  # -1 because we copy original
total_versions_per_image = aug_multiplier
print(f"\n✅ Will create {augmentations_per_image} augmented versions per image")
print(f"   Total = {total_versions_per_image}x per original (1 original + {augmentations_per_image} augmented)\n")

# Clear augmented dataset
if os.path.exists('dataset_augmented'):
    shutil.rmtree('dataset_augmented')
    print("Cleared existing augmented dataset.")

os.makedirs('dataset_augmented/train/images', exist_ok=True)
os.makedirs('dataset_augmented/train/labels', exist_ok=True)
os.makedirs('dataset_augmented/valid/images', exist_ok=True)
os.makedirs('dataset_augmented/valid/labels', exist_ok=True)
os.makedirs('dataset_augmented/test/images', exist_ok=True)
os.makedirs('dataset_augmented/test/labels', exist_ok=True)

# Load classes
classes = load_classes('dataset')
print(f"Detected classes: {classes}")

# YOLOv11 optimized augmentation pipeline
transform = A.Compose([
    A.HorizontalFlip(p=0.5),
    A.VerticalFlip(p=0.1),
    A.RandomBrightnessContrast(brightness_limit=0.2, contrast_limit=0.2, p=0.5),
    A.Blur(blur_limit=(3, 5), p=0.3),
    A.GaussNoise(p=0.3),
    A.ShiftScaleRotate(shift_limit=0.1, scale_limit=0.15, rotate_limit=15, p=0.5),
    A.Affine(shear=(-10, 10), p=0.3),
    A.CoarseDropout(max_holes=5, max_height=10, max_width=10, p=0.2)
], bbox_params=A.BboxParams(format='pascal_voc', label_fields=['class_labels'], min_area=0, min_visibility=0.1))

# Process each split
total_images = 0
for split in ['train', 'valid', 'test']:
    img_dir = os.path.join('dataset', split, 'images')
    label_dir = os.path.join('dataset', split, 'labels')
    
    if not os.path.exists(img_dir):
        print(f"Skipping {split} split (not found)")
        continue
    
    img_files = [f for f in os.listdir(img_dir) if f.endswith(('.jpg', '.png', '.jpeg'))]
    print(f"Processing {split} split: {len(img_files)} images")
    
    for idx, img_file in enumerate(img_files, 1):
        img_path = os.path.join(img_dir, img_file)
        label_file = img_file.replace('.jpg', '.txt').replace('.png', '.txt').replace('.jpeg', '.txt')
        label_path = os.path.join(label_dir, label_file)
        
        # Copy original
        shutil.copy(img_path, os.path.join('dataset_augmented', split, 'images', img_file))
        if os.path.exists(label_path):
            shutil.copy(label_path, os.path.join('dataset_augmented', split, 'labels', label_file))
        
        # Generate augmented versions per image
        for aug_idx in range(augmentations_per_image):
            base_name = os.path.splitext(img_file)[0]
            aug_img_path = os.path.join('dataset_augmented', split, 'images', f"{base_name}_aug{aug_idx}.jpg")
            aug_label_path = os.path.join('dataset_augmented', split, 'labels', f"{base_name}_aug{aug_idx}.txt")
            try:
                augment_image(img_path, label_path, aug_img_path, aug_label_path, transform)
            except Exception as e:
                print(f"Warning: Failed to augment {img_file}: {e}")
        
        if idx % 10 == 0:
            print(f"  Processed {idx}/{len(img_files)} images")
    
    total_images += len(img_files)

print(f"\nAugmentation completed successfully!")
print(f"Total original images: {total_images}")
print(f"Total images with augmentations ({total_versions_per_image}x per original): ~{total_images * total_versions_per_image}")