import os
import cv2
import yaml
from ultralytics import YOLO

def create_data_yaml(augmented_path, classes):
    """Create YAML config file compatible with YOLOv11"""
    # Use absolute paths for better compatibility
    base_path = os.path.abspath(augmented_path)
    data = {
        'path': base_path,
        'train': os.path.join(base_path, 'train', 'images'),
        'val': os.path.join(base_path, 'valid', 'images'),
        'test': os.path.join(base_path, 'test', 'images'),
        'nc': len(classes),
        'names': {i: cls for i, cls in enumerate(classes)}
    }
    with open('data.yaml', 'w') as f:
        yaml.dump(data, f, default_flow_style=False, sort_keys=False)

def load_classes(dataset_path):
    """Load class names from dataset config"""
    yaml_file = os.path.join(dataset_path, 'data.yaml')
    if os.path.exists(yaml_file):
        with open(yaml_file, 'r') as f:
            data = yaml.safe_load(f)
            # Handle both list and dict formats
            names = data.get('names', ['object'])
            if isinstance(names, dict):
                return list(names.values())
            return names
    
    classes_file = os.path.join(dataset_path, 'classes.txt')
    if os.path.exists(classes_file):
        with open(classes_file, 'r') as f:
            return [line.strip() for line in f.readlines()]
    
    return ['object']  # default fallback

def augment_image(img_path, label_path, output_img_path, output_label_path, transform):
    """Augment image with YOLOv11 compatible bbox format"""
    img = cv2.imread(img_path)
    if img is None:
        raise ValueError(f"Cannot read image: {img_path}")
    
    h, w = img.shape[:2]
    
    # Read bboxes in YOLO format (normalized center coords)
    bboxes = []
    class_labels = []
    
    if os.path.exists(label_path):
        with open(label_path, 'r') as f:
            lines = f.readlines()
            for line in lines:
                parts = line.strip().split()
                if len(parts) < 5:
                    continue
                
                class_id = int(parts[0])
                x_center = float(parts[1]) * w
                y_center = float(parts[2]) * h
                width = float(parts[3]) * w
                height = float(parts[4]) * h
                
                # Convert to Pascal VOC format for albumentations
                x1 = x_center - width / 2
                y1 = y_center - height / 2
                x2 = x_center + width / 2
                y2 = y_center + height / 2
                
                bboxes.append([x1, y1, x2, y2])
                class_labels.append(class_id)
    
    # Apply augmentation
    transformed = transform(image=img, bboxes=bboxes, class_labels=class_labels)
    img_aug = transformed['image']
    bboxes_aug = transformed['bboxes']
    class_labels_aug = transformed['class_labels']
    
    # Save augmented image
    cv2.imwrite(output_img_path, img_aug)
    
    # Save augmented labels in YOLO format
    h_aug, w_aug = img_aug.shape[:2]
    with open(output_label_path, 'w') as f:
        for bbox, class_id in zip(bboxes_aug, class_labels_aug):
            x1, y1, x2, y2 = bbox
            # Convert back to YOLO format (normalized center coords)
            x_center = ((x1 + x2) / 2) / w_aug
            y_center = ((y1 + y2) / 2) / h_aug
            width = (x2 - x1) / w_aug
            height = (y2 - y1) / h_aug
            
            # Clamp to valid range [0, 1]
            x_center = max(0, min(1, x_center))
            y_center = max(0, min(1, y_center))
            width = max(0, min(1, width))
            height = max(0, min(1, height))
            
            f.write(f"{int(class_id)} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")