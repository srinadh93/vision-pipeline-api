# Vision Pipeline API - Complete Setup Guide

## Project Overview

You now have a complete end-to-end image classification system with:

✅ **Data Preprocessing** - Caltech-101 dataset download and organization  
✅ **Model Training** - ResNet50 fine-tuning with transfer learning  
✅ **Evaluation** - Performance metrics and confusion matrix  
✅ **REST API** - FastAPI server for inference  
✅ **Containerization** - Docker and Docker Compose  
✅ **Documentation** - Comprehensive README and setup guides  

## Quick Start (5 minutes)

### Step 1: Install Python Dependencies

```powershell
# Navigate to project
cd c:\Users\srina\OneDrive\Desktop\vision-pipeline-api

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Create Environment File

```powershell
# Copy the example environment file
copy .env.example .env
```

### Step 3: Run the Full Pipeline

```powershell
# Download and preprocess data (30-45 minutes for Caltech-101)
python src/preprocess.py

# Train the model (2-4 hours on CPU, 30-60 min on GPU)
python src/train.py

# Evaluate and generate metrics
python src/evaluate.py

# Start the API
python src/api.py
```

Visit `http://localhost:8000/docs` for interactive API documentation.

---

## Detailed Walkthrough

### Phase 1: Environment Setup

#### Create Virtual Environment

```powershell
python -m venv venv
venv\Scripts\activate
```

**On Windows**, if you get an execution policy error:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Install Dependencies

```powershell
pip install -r requirements.txt
```

This installs:
- PyTorch & torchvision for deep learning
- FastAPI & Uvicorn for REST API
- scikit-learn for metrics
- Pillow for image processing

#### Verify Installation

```powershell
python -c "import torch; print(f'PyTorch {torch.__version__}')"
python -c "import fastapi; print(f'FastAPI {fastapi.__version__}')"
```

---

### Phase 2: Data Preprocessing

#### Download Caltech-101

```powershell
python src/preprocess.py
```

**What happens:**
1. Downloads Caltech-101 dataset (~1.6 GB) from official source
2. Extracts the tar.gz archive
3. Organizes images into 101 class directories
4. Splits into 80% training / 20% validation
5. Creates proper directory structure for ImageFolder

**Expected Output:**
```
Dataset Statistics:
  Train classes: 101
  Train images: ~3,030
  Val classes: 101
  Val images: ~757
```

**Directory Structure:**
```
data/
├── train/
│   ├── accordion/          (30 images)
│   ├── airplanes/          (800 images)
│   ├── anchor/
│   └── ... (101 classes)
└── val/
    ├── accordion/
    ├── airplanes/
    └── ...
```

> ⏱️ **Time**: 30-45 minutes (network speed dependent)

---

### Phase 3: Model Training

#### Start Training

```powershell
python src/train.py
```

**Training Process:**
1. **Initialization**: Load pre-trained ResNet50 from ImageNet
2. **Adaptation**: Replace final layer (1000 → 101 classes)
3. **Epochs 1-3**: Train only new classification head
4. **Epochs 4-10**: Unfreeze top layers, fine-tune full model
5. **Saving**: Save best model based on validation accuracy

**What You'll See:**
```
Using device: cuda
Model: resnet50
Batch size: 32
Learning rate: 0.001

Epoch [1/10]
Training: 100%|████| 95/95 [05:23<00:00, 3.39s/batch]
Train Loss: 3.1234, Train Acc: 45.23%
Val Loss: 2.8765, Val Acc: 52.10%
Saving best model with val_acc: 52.10%

...

Epoch [10/10]
Train Loss: 0.2345, Train Acc: 92.15%
Val Loss: 0.5678, Val Acc: 87.50%
Saving best model with val_acc: 87.50%

Training complete! Best validation accuracy: 87.50%
Model saved to model/image_classifier.pth
```

**Key Features:**
- ✅ 4 data augmentation techniques applied
- ✅ Gradual unfreezing strategy for better convergence
- ✅ Saves best model checkpoint automatically
- ✅ Saves class names mapping to `model/classes.txt`

> ⏱️ **Time**: 2-4 hours (CPU), 30-60 minutes (GPU)

---

### Phase 4: Model Evaluation

#### Generate Metrics

```powershell
python src/evaluate.py
```

**Output:**
```
Loaded 757 validation images from 101 classes
Loading model from model/image_classifier.pth...
Evaluating model...
Evaluation: 100%|████| 24/24 [04:23<00:00, 10.98s/batch]

Evaluation Results:
  Accuracy: 0.8750
  Precision (weighted): 0.8756
  Recall (weighted): 0.8743
  Confusion Matrix Shape: (101, 101)

Metrics saved to results/metrics.json
```

**Generated File: `results/metrics.json`**
```json
{
  "accuracy": 0.8750,
  "precision_weighted": 0.8756,
  "recall_weighted": 0.8743,
  "confusion_matrix": [
    [28, 0, 0, 1, ...],
    [0, 15, 2, 0, ...],
    ...
  ]
}
```

> ⏱️ **Time**: 5-10 minutes

---

### Phase 5: API Testing

#### Start the API Server

```powershell
python src/api.py
```

**Output:**
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
Model loaded successfully with 101 classes
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### Test Endpoints

**Health Check:**
```powershell
curl http://localhost:8000/health
```

Response:
```json
{"status": "ok"}
```

**View API Documentation:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

**Make a Prediction:**

Create a test image or use an existing one:
```powershell
$file = "path/to/image.jpg"
curl.exe -X POST -F "file=@$file" http://localhost:8000/predict
```

Response:
```json
{
  "predicted_class": "airplanes",
  "confidence": 0.9456
}
```

**Get Available Classes:**
```powershell
curl http://localhost:8000/classes | python -m json.tool
```

---

### Phase 6: Docker Deployment

#### Build Docker Image

```powershell
# Create .env file first
copy .env.example .env

# Build and run with Docker Compose
docker-compose up --build
```

**Expected Output:**
```
Building api
Step 1/8 : FROM python:3.10-slim
...
Successfully built abc123def456
Creating vision-pipeline-api_api_1...
...
api_1  | INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### Verify Container Health

```powershell
# Check if container is running and healthy
docker-compose ps

# Should show:
# NAME              STATUS
# vision-pipeline-api_api_1   Up X seconds (healthy)
```

#### Test Containerized API

```powershell
# Same endpoints work
curl http://localhost:8000/health
curl -X POST -F "file=@image.jpg" http://localhost:8000/predict
```

#### Stop Container

```powershell
docker-compose down
```

---

## File-by-File Explanation

### `src/config.py`
- Central configuration management
- Loads environment variables from `.env`
- Defines all paths and hyperparameters
- Easy to modify without touching source code

### `src/preprocess.py`
- Downloads Caltech-101 dataset
- Extracts and organizes files
- Creates train/val split
- Verifies directory structure

### `src/train.py`
- Loads preprocessed data
- Applies augmentation: RandomResizedCrop, RandomHorizontalFlip, ColorJitter, RandomRotation
- Initializes ResNet50 from ImageNet
- Fine-tunes with gradual unfreezing
- Saves best model checkpoint

### `src/evaluate.py`
- Loads saved model
- Runs inference on validation set
- Computes: accuracy, precision, recall, confusion matrix
- Saves results to `results/metrics.json`

### `src/api.py`
- FastAPI application with 3 endpoints
- `/health` - Health check for Docker
- `/predict` - Image classification
- `/classes` - List available classes
- Handles errors gracefully
- Loads model on startup

### `Dockerfile`
- Based on Python 3.10 slim image
- Installs dependencies
- Copies application code
- Exposes API_PORT
- Configures health check
- Runs with Uvicorn

### `docker-compose.yml`
- Defines `api` service
- Mounts model and results directories
- Sets environment variables from `.env`
- Configures health check
- Exposes port mapping

---

## Performance Expectations

### Model Training
- **First 3 epochs**: 50-70% accuracy (training base classifier)
- **Epochs 4-10**: Rapid improvement to 85-90% accuracy
- **Final**: 85-95% accuracy on Caltech-101

### Inference Speed
- **CPU**: ~100-200 ms per image
- **GPU**: ~10-20 ms per image

### Model Size
- **ResNet50**: ~100-120 MB
- **Compressed**: ~50 MB (with quantization)

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'torch'"
```powershell
# Solution: Install dependencies
pip install -r requirements.txt
```

### Issue: "CUDA out of memory"
```powershell
# Solution: Reduce batch size in .env
BATCH_SIZE=16  # Instead of 32
```

### Issue: Network timeout during dataset download
```powershell
# Solution: Run preprocess.py again (resumes download)
python src/preprocess.py
```

### Issue: Docker container fails to start
```powershell
# Check logs
docker-compose logs api

# Rebuild from scratch
docker-compose down --rmi all
docker-compose up --build
```

### Issue: API returns "Model not found"
```powershell
# Ensure model exists
ls model/image_classifier.pth  # PowerShell
# Or: dir model/image_classifier.pth  # Windows CMD

# If missing, run training first
python src/train.py
```

---

## Next Steps

### 1. Customize Model
Edit `src/train.py` to:
- Use different pre-trained models (VGG, MobileNet, EfficientNet)
- Adjust learning rates and epochs
- Modify augmentation strategies

### 2. Use Different Dataset
Edit `src/preprocess.py` to:
- Download different datasets (CIFAR-10, STL-10)
- Implement custom data loading logic
- Support different folder structures

### 3. Deploy to Production
- Upload to AWS EC2 with GPU
- Use AWS ECR for Docker image registry
- Deploy with Docker Compose or Kubernetes
- Add authentication/rate limiting

### 4. Add Web UI
Create a Streamlit app:
```python
# app_ui.py
import streamlit as st
import requests
from PIL import Image

uploaded_file = st.file_uploader("Choose an image")
if uploaded_file:
    image = Image.open(uploaded_file)
    st.image(image)
    
    files = {'file': uploaded_file}
    response = requests.post('http://localhost:8000/predict', files=files)
    result = response.json()
    st.write(f"Class: {result['predicted_class']}")
    st.write(f"Confidence: {result['confidence']:.2%}")
```

Run with: `streamlit run app_ui.py`

---

## Directory Structure Reference

```
vision-pipeline-api/
├── data/                          # Dataset (git ignored)
│   ├── train/
│   │   ├── accordion/             # ~30 images
│   │   ├── airplanes/             # ~800 images
│   │   └── ... (101 classes)
│   └── val/
│       ├── accordion/
│       └── ...
├── model/                         # Trained models
│   ├── image_classifier.pth       # Main model weights
│   └── classes.txt                # Class name mapping
├── results/                       # Evaluation results
│   └── metrics.json               # Performance metrics
├── src/                           # Source code
│   ├── api.py                     # FastAPI application
│   ├── config.py                  # Configuration
│   ├── evaluate.py                # Evaluation script
│   ├── preprocess.py              # Data preprocessing
│   ├── train.py                   # Training script
│   └── __init__.py
├── tests/                         # Test directory
├── .env                           # Environment variables (created)
├── .env.example                   # Environment template
├── .gitignore                     # Git ignore rules
├── docker-compose.yml             # Docker Compose config
├── Dockerfile                     # Docker image definition
├── README.md                      # Main documentation
├── requirements.txt               # Python dependencies
└── SETUP_GUIDE.md                # This file
```

---

## Essential Commands Reference

```powershell
# Setup
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env

# Pipeline execution
python src/preprocess.py      # Download and organize data
python src/train.py           # Train the model
python src/evaluate.py        # Generate metrics
python src/api.py             # Start API server

# Docker
docker-compose up --build     # Build and start
docker-compose ps             # Check status
docker-compose logs api       # View logs
docker-compose down           # Stop

# Testing
curl http://localhost:8000/health                              # Health check
curl -X POST -F "file=@image.jpg" http://localhost:8000/predict  # Prediction
curl http://localhost:8000/classes                             # List classes

# Deactivate environment
deactivate
```

---

## Project Completion Checklist

- [x] Directory structure created
- [x] Configuration files (.env.example, config.py)
- [x] Requirements.txt with all dependencies
- [x] Data preprocessing script
- [x] Model training script with augmentation
- [x] Model evaluation script with metrics
- [x] REST API with /predict and /health endpoints
- [x] Dockerfile for containerization
- [x] docker-compose.yml for orchestration
- [x] README with comprehensive documentation
- [x] .gitignore for proper version control
- [x] Error handling in API
- [x] Health checks for Docker

---

## Support Resources

- **PyTorch Docs**: https://pytorch.org/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com
- **Docker Docs**: https://docs.docker.com
- **Caltech-101**: http://www.vision.caltech.edu/Image_Datasets/Caltech101/
- **ResNet Paper**: https://arxiv.org/abs/1512.03385

---

**Your Vision Pipeline API is ready to use!** 🚀

Start with: `python src/preprocess.py`
