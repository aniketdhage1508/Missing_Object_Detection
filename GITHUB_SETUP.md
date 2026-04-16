# 🐙 GitHub Setup & Large Files Management Guide

## Overview

This guide explains how to properly set up your Missing Object Detection repository for GitHub, including handling of large files (datasets and models).

---

## 📚 Table of Contents

1. [Initial GitHub Setup](#initial-github-setup)
2. [Using .gitignore (Recommended)](#using-gitignore-recommended)
3. [Using Git LFS (Large File Storage)](#using-git-lfs-large-file-storage)
4. [Best Practices](#best-practices)
5. [Sharing Large Files](#sharing-large-files)

---

## Initial GitHub Setup

### Step 1: Initialize Git Repository

```bash
cd Missing_Object_Detection

# Initialize git if not already done
git init

# Add GitHub remote
git remote add origin https://github.com/your-username/Missing_Object_Detection.git

# Create initial commit
git add .gitignore README.md requirements.txt *.py
git commit -m "Initial commit: YOLOv11 missing object detection project"

# Push to GitHub
git branch -M main
git push -u origin main
```

### Step 2: Verify .gitignore is Active

```bash
# Check what files git would track (should NOT include large datasets)
git status

# Verify large files are ignored
git ls-files | grep -E "(dataset|runs|\.pt|__pycache__)"
# Should return nothing if properly ignored
```

---

## Using .gitignore (Recommended)

### What Gets Ignored

The `.gitignore` file already configured prevents these from being committed:

```
✗ Virtual Environment (venv/)
✗ Python Cache (__pycache__/)
✗ Datasets (dataset/, dataset_augmented/)
✗ Model Weights (*.pt, runs/)
✗ Training Output (inference_results/, training_plots/)
✗ OS Files (.DS_Store, Thumbs.db)
```

### What WILL Be Committed

```
✓ Source code (*.py files)
✓ README.md and documentation
✓ requirements.txt
✓ .gitignore
✓ Training guide and notes
✓ data.yaml configuration
```

### Advantages
- ✅ Simple setup
- ✅ Prevents accidental large file commits
- ✅ Works by default
- ✅ Free (no LFS storage costs)

### Disadvantages
- ❌ Can't version control models and datasets in GitHub
- ❌ Need external storage for sharing

---

## Using Git LFS (Large File Storage)

Use this if you want to version control large files like models and datasets.

### Prerequisites

**macOS:**
```bash
brew install git-lfs
```

**Linux (Ubuntu/Debian):**
```bash
curl -s https://packagecloud.io/install/repositories/github/git-lfs/script.deb.sh | sudo bash
sudo apt-get install git-lfs
```

**Windows:**
Download from https://git-lfs.github.com and run installer

### Setup Git LFS

```bash
# Initialize Git LFS
git lfs install

# Track large file types
git lfs track "*.pt"          # YOLO model weights
git lfs track "dataset/**"    # Dataset files
git lfs track "runs/**"       # Training outputs (optional)

# Add the .gitattributes file git created
git add .gitattributes

# Commit
git commit -m "Configure Git LFS for large files"
```

### Add Large Files to Repository

```bash
# Now when you add large files, they'll be tracked by LFS
git add dataset/
git add runs/detect/*/weights/best.pt
git commit -m "Add dataset and trained models"

# Push to GitHub
git push origin main
```

### View LFS Status

```bash
# See which files are tracked by LFS
git lfs ls-files

# See LFS storage quota (if on GitHub Pro)
git lfs quota
```

### Advantages
- ✅ Keep large files in GitHub
- ✅ Full version control history
- ✅ Transparent to end users (they clone normally)

### Disadvantages
- ❌ LFS requires setup
- ❌ May have storage/bandwidth costs (GitHub gives 1GB free)
- ❌ Slightly slower clones

### GitHub LFS Quotas
- **Free plans**: 1 GB storage, 1 GB/month bandwidth
- **Pro/Team plans**: Higher limits
- **Enterprise**: Unlimited

---

## Best Practices

### 1. Commit Only Code, Not Data

```bash
# ✅ DO commit
git add requirements.txt train.py augment.py infer.py utils.py
git add README.md training_guide.txt

# ❌ DON'T commit (unless using LFS)
git add dataset/
git add runs/
git add *.pt
```

### 2. Create .gitkeep for Empty Directories

```bash
# So directories exist without content
echo "" > dataset/.gitkeep
echo "" > inference_results/.gitkeep
echo "" > training_plots/.gitkeep

git add dataset/.gitkeep inference_results/.gitkeep training_plots/.gitkeep
git commit -m "Add directory placeholders"
```

### 3. Document Requirements

Update `requirements.txt` with all dependencies:

```
ultralytics>=8.0.0
opencv-python>=4.8.0
albumentations>=1.3.0
PyYAML>=6.0
numpy>=1.24.0
pandas>=1.5.0
torch>=2.0.0  # Specify version
torchvision>=0.15.0
```

### 4. Add Download Instructions in README

Include clear instructions for obtaining datasets and models:

```markdown
## Dataset Download

1. Download from: https://universe.roboflow.com/...
2. Extract to: `dataset/` folder
3. Run: `python train.py`
```

### 5. Use .env for Sensitive Config

If you have API keys or sensitive paths:

```bash
# Create .env file (not committed)
echo "ROBOFLOW_API_KEY=your_key" > .env
echo "MODEL_PATH=path/to/model" >> .env

# In Python, load it:
from dotenv import load_dotenv
import os
load_dotenv()
API_KEY = os.getenv('ROBOFLOW_API_KEY')
```

---

## Sharing Large Files

### Option 1: Cloud Storage (Recommended)

**Google Drive:**
```bash
# Create shared folder
# Get shareable link
# Add to README:
# Dataset: https://drive.google.com/drive/folders/...
# Pre-trained model: https://drive.google.com/file/d/...
```

**OneDrive/Dropbox/AWS S3:**
Similar approach with respective storage services

### Option 2: GitHub Releases

```bash
# Create compressed dataset
tar -czf dataset.tar.gz dataset/

# Upload via GitHub CLI
gh release create v1.0 --title "First Release" dataset.tar.gz

# Or upload manually on GitHub web UI
```

### Option 3: Kaggle Datasets

```bash
# Upload to Kaggle
# Get download URL
# Share in documentation
```

---

## Common Workflows

### Scenario 1: Collaborator Cloning Repository

```bash
# Collaborator clones repo
git clone https://github.com/your-username/Missing_Object_Detection.git
cd Missing_Object_Detection

# Install dependencies
source venv/bin/activate
pip install -r requirements.txt

# Download dataset
# (Follow README instructions - download from shared link)
unzip dataset.zip  # or download from Google Drive

# Train model
python train.py
```

### Scenario 2: Updating Repository with New Model

```bash
# After training, you have new best.pt
ls runs/detect/train/weights/best.pt

# Option A: Using Git LFS
git add runs/detect/train/weights/best.pt
git commit -m "Add trained model for v1.1"
git push origin main

# Option B: Not using LFS (upload to cloud)
# Upload runs/ folder to Google Drive
# Update README with new download link
git add README.md
git commit -m "Update with new model link"
git push origin main
```

### Scenario 3: Clean Repository of Accidental Large Files

```bash
# If you accidentally committed large files:
git rm --cached dataset/
git rm --cached runs/
git commit -m "Remove large files from git history"

# Or use BFG Repo-Cleaner for history cleanup
bfg --delete-folders dataset
git reflog expire --expire=now --all
git gc --prune=now --aggressive
git push --force-with-lease
```

---

## Troubleshooting

### "fatal: 'origin' does not appear to be a 'git' repository"

```bash
# Add remote first
git remote add origin https://github.com/username/repo.git
```

### Large file accidentally committed

```bash
# Remove from current version (but not history)
git rm --cached large_file.pt
echo "*.pt" >> .gitignore
git add .gitignore
git commit -m "Stop tracking large files"

# To remove from history, use BFG Repo-Cleaner
```

### Git LFS not installed error

```bash
git lfs install  # Install LFS
```

### Files still being tracked despite .gitignore

```bash
# Remove from git's cache
git rm -r --cached .
git add .
git commit -m "Remove cached files"

# Verify
git status
```

---

## Recommended Repository Structure

```
Missing_Object_Detection/
├── .git/              # Git repository
├── .gitignore         # Ignore large files
├── README.md          # Project overview + setup
├── GITHUB_SETUP.md    # This file
├── requirements.txt   # Python dependencies
├── src/
│   ├── train.py
│   ├── augment.py
│   ├── infer.py
│   └── utils.py
├── dataset/           # (gitignored - download separately)
├── venv/              # (gitignored - create locally)
└── runs/              # (gitignored - generated during training)
```

---

## Summary

| Aspect | With .gitignore | With Git LFS |
|--------|----------------|-------------|
| Setup | ✅ Easy | ⚠️ Requires installation |
| GitHub storage | ✅ Minimal | ❌ Uses quota |
| Collaborate | ⚠️ Share data externally | ✅ Everything in GitHub |
| Cost | ✅ Free | ⚠️ Potential LFS costs |
| Speed | ✅ Fast | ⚠️ Slightly slower |
| Recommended for | Most projects | ML teams with storage |

**For this project: Use .gitignore + share datasets via Google Drive**

---

## Quick Reference Commands

```bash
# Check what will be committed
git status

# Add files (excluding .gitignore)
git add .

# Commit
git commit -m "Your message"

# Push to GitHub
git push origin main

# See all tracked files
git ls-files

# See which files are ignored
git status --ignored

# Verify .gitignore works
git check-ignore -v dataset/
```

---

## Resources

- [Git LFS Documentation](https://git-lfs.github.com/)
- [gitignore Best Practices](https://git-scm.com/docs/gitignore)
- [GitHub Docs - Ignoring Files](https://docs.github.com/en/get-started/getting-started-with-git/ignoring-files)
- [BFG Repo-Cleaner](https://rtyley.github.io/bfg-repo-cleaner/) - Remove large files from history
