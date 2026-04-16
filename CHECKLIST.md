# ✅ Pre-Launch Checklist

Use this checklist before your first training, inference, or GitHub push.

---

## 🔧 Initial Setup

- [ ] **Python installed** (version 3.8+)
  ```bash
  python --version  # Should show 3.8 or higher
  ```

- [ ] **Virtual environment created**
  ```bash
  ls -la venv/  # Should exist
  source venv/bin/activate  # Or venv\Scripts\activate on Windows
  ```

- [ ] **Dependencies installed**
  ```bash
  pip list | grep -i ultralytics  # Should be listed
  python verify_setup.py  # Run diagnostic
  ```

- [ ] **Dataset downloaded**
  ```bash
  ls dataset/train/images | head -1  # Should show an image file
  ls dataset/data.yaml  # Should exist
  ```

---

## 🎯 Before First Training

- [ ] **Verification complete**
  ```bash
  python verify_setup.py  # Should show "All checks passed"
  ```

- [ ] **Virtual environment activated**
  ```bash
  # You should see (venv) in your terminal prompt
  which python  # Should point to venv/bin/python
  ```

- [ ] **Data directory structure correct**
  ```bash
  # These directories should exist:
  ls dataset/train/images
  ls dataset/train/labels
  ls dataset/valid/images
  ls dataset/valid/labels
  cat dataset/data.yaml  # Should show class definitions
  ```

- [ ] **Training configuration reviewed**
  ```bash
  # Open train.py and verify:
  # DEVICE = 'cpu' (or 0 for GPU)
  # EPOCHS = 50
  # BATCH_SIZE = 16 (or appropriate for your GPU)
  ```

- [ ] **Tests scripted pass**
  ```bash
  python -c "from ultralytics import YOLO; print('✅ YOLO OK')"
  python -c "import cv2; print('✅ OpenCV OK')"
  python -c "import albumentations; print('✅ Albumentations OK')"
  ```

---

## 📊 During Training

- [ ] **Monitor training metrics**
  - [ ] Loss should decrease over epochs
  - [ ] mAP50-95 should increase
  - [ ] Check `training_guide.txt` for understanding metrics

- [ ] **Check for errors**
  - [ ] Watch for NaN losses (indicates learning rate issue)
  - [ ] Watch for memory errors (reduce batch size if occurs)
  - [ ] Training should not crash abruptly

- [ ] **Training completed successfully**
  ```bash
  ls runs/detect/train/weights/best.pt  # Should exist
  ```

---

## 🔍 Before Inference

- [ ] **Model weights exist**
  ```bash
  ls -la runs/detect/train/weights/best.pt
  ```

- [ ] **Inference config checked**
  ```bash
  # In infer.py, verify:
  MODEL_PATH = 'runs/detect/train/weights/best.pt'
  SOURCE = 'dataset/test/images'  # or path to image
  CONFIDENCE = 0.5
  ```

- [ ] **Source images/folder valid**
  ```bash
  ls dataset/test/images/ | head -1  # Should show images
  ```

- [ ] **Results folder writable**
  ```bash
  touch inference_results/.test && rm inference_results/.test
  ```

---

## 🐙 Before GitHub Push

### Git Configuration

- [ ] **Git installed and configured**
  ```bash
  git --version  # Should show version
  git config user.name  # Should show your name
  git config user.email  # Should show your email
  ```

- [ ] **.gitignore properly configured**
  ```bash
  cat .gitignore | grep -E "venv|dataset|runs|__pycache__"
  # Should show all these entries
  ```

- [ ] **Git initialized**
  ```bash
  git status  # Should work without errors
  ```

### File Status

- [ ] **No large files in git**
  ```bash
  git ls-files | grep -E "(dataset|\.pt|runs)" 
  # Should return NOTHING (empty)
  ```

- [ ] **Only code files tracked**
  ```bash
  git ls-files | head -20
  # Should show: *.py, requirements.txt, README.md, .gitignore, etc.
  ```

- [ ] **Documentation files added**
  ```bash
  git ls-files | grep -E "\.md|\.txt"
  # Should show: README.md, QUICKSTART.md, GITHUB_SETUP.md, etc.
  ```

### Pre-Push Review

- [ ] **Review changes**
  ```bash
  git status  # Should show files you want to commit
  git diff --stat  # Shows what will change
  ```

- [ ] **Test clone would work**
  ```bash
  # Verify files are there but large files are not:
  git ls-files | wc -l
  du -sh .git  # .git folder should be small (< 10 MB)
  ```

- [ ] **Remote configured**
  ```bash
  git remote -v  # Should show your GitHub URL
  ```

- [ ] **Can push without errors**
  ```bash
  git push -u origin main --dry-run  # Test push without actually pushing
  ```

---

## 📦 Data & Models Sharing

- [ ] **Dataset uploaded to cloud**
  - [ ] Google Drive link ready
  - [ ] Link added to README.md
  - [ ] OR Git LFS configured (if versioning in GitHub)

- [ ] **Trained model available**
  - [ ] Best.pt uploaded to cloud
  - [ ] Link shared in README
  - [ ] Version number documented

- [ ] **shared instructions clear**
  ```bash
  # README should have:
  # - Download link for dataset
  # - Instructions to extract
  # - How to download model (if released)
  ```

---

## 🚀 Final Pre-Launch

- [ ] **README.md complete**
  ```bash
  # Contains:
  # - Project description
  # - Setup instructions
  # - Usage examples
  # - Troubleshooting
  # - Links to other docs
  ```

- [ ] **QUICKSTART.md exists**
  ```bash
  ls QUICKSTART.md  # Should exist
  # For users to start in 5 minutes
  ```

- [ ] **verify_setup.py runnable**
  ```bash
  python verify_setup.py
  # Should pass all or most checks
  ```

- [ ] **TROUBLESHOOTING.md available**
  ```bash
  ls TROUBLESHOOTING.md  # Should exist
  ```

---

## 🎯 Verification Commands

Run these to verify everything:

```bash
# 1. Setup verification
python verify_setup.py

# 2. Git status
git status
git ls-files | wc -l
du -sh .git

# 3. Data integrity
ls dataset/train/images | wc -l
ls dataset/train/labels | wc -l

# 4. Code quality
flake8 *.py --max-line-length=120 2>/dev/null || echo "flake8 not installed"

# 5. Import check
python -c "from train import *; from augment import *; from infer import *; print('✅ All imports OK')"

# 6. Documentation check
ls *.md *.txt | grep -E "(README|QUICK|GITHUB|TROUBLE|training)"
```

---

## 📋 Pre-GitHub Push Checklist (Final)

```bash
# 1. Verify setup
python verify_setup.py

# 2. Clean up
rm -rf __pycache__/ .pytest_cache/ *.egg-info/
find . -name "*.pyc" -delete

# 3. Check git status
git status

# 4. Verify large files not tracked
git ls-files | wc -l  # Should be < 30
du -sh .git  # Should be < 10 MB

# 5. Create initial commit
git add .
git commit -m "Initial commit: YOLOv11 missing object detection with comprehensive documentation"

# 6. Verify commit
git log --oneline | head -5

# 7. Ready to push
echo "✅ Everything verified! Ready to: git push origin main"
```

---

## 🆘 If Something Fails

| Failing Check | Action |
|---------------|--------|
| Python version < 3.8 | Install Python 3.8+ |
| Dependencies missing | Run `pip install -r requirements.txt` |
| Dataset not found | Download from Roboflow |
| verify_setup.py fails | Check TROUBLESHOOTING.md |
| Git configuration | Run `git config --global user.name "Your Name"` |
| Large files in git | Run `git rm --cached <file>` |
| Still stuck | Read TROUBLESHOOTING.md or run `python verify_setup.py` again |

---

## 📊 Expected Folder Sizes After Training

Typical sizes after running the pipeline:

```
venv/                    ~200 MB (ignored by .gitignore)
dataset/                 ~500 MB - 2 GB (ignored by .gitignore)
dataset_augmented/       ~2 GB - 8 GB (ignored by .gitignore)
runs/detect/train/       ~100 MB - 500 MB (ignored by .gitignore)
.git/                    ~1 MB - 5 MB (your actual code)
```

**Don't commit the large folders!** They should all be ignored by `.gitignore`.

---

## ✨ Success Criteria

You're ready when:

✅ `python verify_setup.py` passes all checks
✅ Training runs without errors
✅ Model produces predictions on test images
✅ `git status` shows no large files
✅ `.git` folder is < 10 MB
✅ `README.md` is comprehensive and complete
✅ All documentation files exist
✅ `.gitignore` prevents large file commits

---

## 🎉 Celebration Checklist

Once everything is working:

- [ ] **First successful augmentation** ✨
  ```bash
  python augment.py  # Creates more training data
  ```

- [ ] **First successful training** 🎯
  ```bash
  python train.py  # Trains the model
  ```

- [ ] **First successful inference** 🎬
  ```bash
  python infer.py  # Makes predictions
  ```

- [ ] **First GitHub push** 🚀
  ```bash
  git push origin main  # Shares code
  ```

- [ ] **First model trained** 🏆
  Successfully trained and tested the YOLOv11 model!

---

## 📞 If You Get Stuck

In order of what to try:

1. **Run** `python verify_setup.py` - diagnoses most issues
2. **Check** [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - organized by problem type
3. **Read** [QUICKSTART.md](QUICKSTART.md) - step-by-step basics
4. **Review** [README.md](README.md) - comprehensive guide
5. **Check** [GITHUB_SETUP.md](GITHUB_SETUP.md) - for Git issues

---

**Last Updated:** April 2026
**Status:** Ready for production use
