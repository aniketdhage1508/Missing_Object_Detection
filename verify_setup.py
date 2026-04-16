#!/usr/bin/env python3
"""
🔍 Setup Verification Script
Checks if all dependencies and configurations are correctly set up.

Usage:
    python verify_setup.py
"""

import sys
import subprocess
from pathlib import Path

# Color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'


def print_header(text):
    """Print formatted header"""
    print(f"\n{BLUE}{'='*80}{RESET}")
    print(f"{BLUE}{text.center(80)}{RESET}")
    print(f"{BLUE}{'='*80}{RESET}\n")


def print_success(text):
    """Print success message"""
    print(f"{GREEN}✅ {text}{RESET}")


def print_error(text):
    """Print error message"""
    print(f"{RED}❌ {text}{RESET}")


def print_warning(text):
    """Print warning message"""
    print(f"{YELLOW}⚠️  {text}{RESET}")


def print_info(text):
    """Print info message"""
    print(f"{BLUE}ℹ️  {text}{RESET}")


def check_python_version():
    """Check if Python version is >= 3.8"""
    print_header("1. Python Version Check")
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    
    if version.major >= 3 and version.minor >= 8:
        print_success(f"Python {version_str} (Required: 3.8+)")
        return True
    else:
        print_error(f"Python {version_str} (Required: 3.8+)")
        return False


def check_module(module_name, display_name=None):
    """Check if a module is installed"""
    display_name = display_name or module_name
    try:
        __import__(module_name)
        print_success(f"{display_name} installed")
        return True
    except ImportError:
        print_error(f"{display_name} NOT installed")
        return False


def check_dependencies():
    """Check if all dependencies are installed"""
    print_header("2. Python Dependencies Check")
    
    dependencies = [
        ('ultralytics', 'Ultralytics YOLO'),
        ('cv2', 'OpenCV'),
        ('albumentations', 'Albumentations'),
        ('yaml', 'PyYAML'),
        ('numpy', 'NumPy'),
        ('pandas', 'Pandas'),
        ('torch', 'PyTorch'),
        ('torchvision', 'TorchVision'),
    ]
    
    results = []
    for module_name, display_name in dependencies:
        results.append(check_module(module_name, display_name))
    
    return all(results)


def check_gpu():
    """Check if GPU is available"""
    print_header("3. GPU Availability Check")
    
    try:
        import torch
        if torch.cuda.is_available():
            print_success(f"GPU detected: {torch.cuda.get_device_name(0)}")
            print_info(f"CUDA Version: {torch.version.cuda}")
            return True
        else:
            print_warning("No GPU detected - will use CPU")
            print_info("For faster training, install CUDA-enabled PyTorch")
            return False
    except ImportError:
        print_error("PyTorch not found - cannot check GPU")
        return False


def check_dataset():
    """Check if dataset folder structure exists"""
    print_header("4. Dataset Check")
    
    dataset_path = Path('dataset')
    
    if not dataset_path.exists():
        print_error("Dataset folder not found")
        print_info("Download from: https://universe.roboflow.com/dsjourney/empty-spaces-detection-in-shelf-data")
        return False
    
    required_dirs = [
        'dataset/train/images',
        'dataset/train/labels',
        'dataset/valid/images',
        'dataset/valid/labels',
    ]
    
    optional_dirs = [
        'dataset/test/images',
        'dataset/test/labels',
    ]
    
    all_valid = True
    
    print_info("Checking required directories:")
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists():
            file_count = len(list(path.glob('*')))
            print_success(f"  {dir_path} ({file_count} files)")
        else:
            print_error(f"  {dir_path} (missing)")
            all_valid = False
    
    print_info("Checking optional directories:")
    for dir_path in optional_dirs:
        path = Path(dir_path)
        if path.exists():
            file_count = len(list(path.glob('*')))
            print_success(f"  {dir_path} ({file_count} files)")
        else:
            print_warning(f"  {dir_path} (not found - optional)")
    
    # Check for data.yaml
    if Path('dataset/data.yaml').exists():
        print_success("  dataset/data.yaml found")
    else:
        print_error("  dataset/data.yaml missing")
        all_valid = False
    
    return all_valid


def check_project_structure():
    """Check if project files exist"""
    print_header("5. Project Structure Check")
    
    required_files = [
        'train.py',
        'augment.py',
        'infer.py',
        'utils.py',
        'requirements.txt',
        'README.md',
        '.gitignore',
    ]
    
    optional_files = [
        'training_guide.txt',
        'QUICKSTART.md',
        'GITHUB_SETUP.md',
    ]
    
    all_valid = True
    
    print_info("Required files:")
    for file in required_files:
        path = Path(file)
        if path.exists():
            size_kb = path.stat().st_size / 1024
            print_success(f"  {file} ({size_kb:.1f} KB)")
        else:
            print_error(f"  {file} (missing)")
            all_valid = False
    
    print_info("\nOptional files:")
    for file in optional_files:
        path = Path(file)
        if path.exists():
            print_success(f"  {file}")
        else:
            print_warning(f"  {file} (not found)")
    
    return all_valid


def check_git():
    """Check Git and .gitignore configuration"""
    print_header("6. Git Configuration Check")
    
    git_installed = subprocess.run(
        ['git', '--version'],
        capture_output=True,
        text=True
    ).returncode == 0
    
    if git_installed:
        result = subprocess.run(
            ['git', '--version'],
            capture_output=True,
            text=True
        )
        print_success(f"Git installed: {result.stdout.strip()}")
    else:
        print_warning("Git not installed")
    
    # Check .gitignore
    gitignore_path = Path('.gitignore')
    if gitignore_path.exists():
        print_success(".gitignore found")
        
        # Check if important entries are in .gitignore
        with open(gitignore_path) as f:
            gitignore_content = f.read()
        
        important_entries = ['venv/', 'dataset/', '__pycache__', 'runs/']
        for entry in important_entries:
            if entry in gitignore_content:
                print_success(f"  .gitignore excludes: {entry}")
            else:
                print_warning(f"  .gitignore missing: {entry}")
    else:
        print_error(".gitignore not found")
        return False
    
    return True


def check_model_weights():
    """Check if pre-trained model weights are available"""
    print_header("7. Model Weights Check")
    
    model_files = ['yolo11n.pt', 'yolo11s.pt', 'yolo11m.pt']
    
    print_info("Checking pre-trained weights:")
    found_count = 0
    for model in model_files:
        path = Path(model)
        if path.exists():
            size_mb = path.stat().st_size / (1024 * 1024)
            print_success(f"  {model} ({size_mb:.1f} MB)")
            found_count += 1
        else:
            print_info(f"  {model} (not found - will download on first use)")
    
    if found_count == 0:
        print_warning("No pre-trained weights found")
        print_info("They will be automatically downloaded on first training")
        return True
    
    return True


def check_virtual_env():
    """Check if running in virtual environment"""
    print_header("8. Virtual Environment Check")
    
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    
    if in_venv:
        print_success(f"Running in virtual environment: {sys.prefix}")
        return True
    else:
        print_warning("NOT running in virtual environment")
        print_info("Recommended: source venv/bin/activate (macOS/Linux)")
        print_info("           or venv\\Scripts\\activate (Windows)")
        return False


def check_disk_space():
    """Check available disk space"""
    print_header("9. Disk Space Check")
    
    try:
        import shutil
        total, used, free = shutil.disk_usage('.')
        free_gb = free / (1024**3)
        
        if free_gb > 10:
            print_success(f"Available disk space: {free_gb:.1f} GB")
            return True
        elif free_gb > 2:
            print_warning(f"Available disk space: {free_gb:.1f} GB (recommended: 10+ GB)")
            return True
        else:
            print_error(f"Low disk space: {free_gb:.1f} GB (need at least 2 GB)")
            return False
    except Exception as e:
        print_warning(f"Could not check disk space: {e}")
        return True


def main():
    """Run all checks"""
    print(f"\n{BLUE}")
    print("╔" + "="*78 + "╗")
    print("║" + "🔍 Missing Object Detection - Setup Verification".center(78) + "║")
    print("╚" + "="*78 + "╝")
    print(f"{RESET}")
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("GPU", check_gpu),
        ("Dataset", check_dataset),
        ("Project Structure", check_project_structure),
        ("Git Configuration", check_git),
        ("Model Weights", check_model_weights),
        ("Virtual Environment", check_virtual_env),
        ("Disk Space", check_disk_space),
    ]
    
    results = []
    for name, check_func in checks:
        result = check_func()
        results.append((name, result))
    
    # Summary
    print_header("Summary")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\n{BLUE}Results:{RESET}")
    for name, result in results:
        status = f"{GREEN}✅ PASS{RESET}" if result else f"{RED}❌ FAIL{RESET}"
        print(f"  {name:<30} {status}")
    
    print(f"\n{BLUE}Score: {passed}/{total}{RESET}\n")
    
    if passed == total:
        print_success("All checks passed! You're ready to start training.")
        print(f"\n{BLUE}Next steps:{RESET}")
        print("  1. Read QUICKSTART.md for quick setup")
        print("  2. Run: python augment.py")
        print("  3. Run: python train.py")
        print("  4. Run: python infer.py")
        return 0
    elif passed >= total - 2:
        print_warning("Most checks passed. Some optional items are missing.")
        print(f"\n{BLUE}You can still:{RESET}")
        print("  1. Start training if dataset is available")
        print("  2. Models will download automatically on first use")
        return 0
    else:
        print_error("Some critical checks failed. Please fix issues and run again.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
