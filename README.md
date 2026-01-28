# Vision Pipeline API - Image Classification System

## Overview

This project implements an end-to-end image classification system using transfer learning. It demonstrates a production-ready machine learning pipeline that includes data preprocessing, model training with fine-tuning, evaluation, and deployment as a containerized REST API.

The system uses ResNet50, a powerful pre-trained CNN, and fine-tunes it on the Caltech-101 dataset to achieve high accuracy on image classification tasks. The trained model is deployed as a FastAPI REST service, making predictions accessible through simple HTTP requests.

## Project Structure

```
vision-pipeline-api/
├── data/                      # Dataset directories (created during preprocessing)
│   ├── train/                 # Training images organized by class
│   └── val/                   # Validation images organized by class
├── model/                     # Saved model artifacts
│   ├── image_classifier.pth   # Fine-tuned ResNet50 weights
│   └── classes.txt            # Class names mapping
├── results/                   # Evaluation results
│   └── metrics.json           # Model performance metrics
├── src/                       # Source code
│   ├── __init__.py
│   ├── api.py                 # FastAPI REST API server
│   ├── config.py              # Configuration management
│   ├── evaluate.py            # Model evaluation script
│   ├── preprocess.py          # Data preprocessing and download
│   └── train.py               # Model training script
├── tests/                     # Test suite (optional)
├── .env.example               # Environment variables template
├── .env                       # Environment variables (created from .env.example)
├── Dockerfile                 # Docker image configuration
├── docker-compose.yml         # Docker Compose orchestration
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Technology Stack

### Core Libraries
- **PyTorch**: Deep learning framework for model training and inference
- **torchvision**: Pre-trained models and image utilities
- **FastAPI**: Modern web framework for REST API
- **Uvicorn**: ASGI server for running FastAPI
- **scikit-learn**: Machine learning utilities (metrics, confusion matrix)
- **PIL**: Image processing

### Deployment
- **Docker**: Containerization for consistent environments
- **Docker Compose**: Multi-container orchestration

## Quick Start

### 1. Prerequisites

- Python 3.10+
- Docker and Docker Compose (for containerized deployment)
- CUDA-capable GPU (optional, but recommended for faster training)

### 2. Installation

Clone the repository and set up the environment:

```bash
# Navigate to project directory
cd vision-pipeline-api

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from template
cp .env.example .env
```

### 3. Data Preparation

Download and preprocess the Caltech-101 dataset:

```bash
python src/preprocess.py
```

This script will:
- Download the Caltech-101 dataset (1.6GB)
- Extract and organize images into train/val directories
- Create a directory structure suitable for ImageFolder loading
- Display dataset statistics

**Expected output:**
- 101 classes with approximately 30 images per class
- ~80% for training, ~20% for validation

### 4. Model Training

Fine-tune the ResNet50 model on your dataset:

```bash
python src/train.py
```

This script will:
- Load the preprocessed data with augmentation
- Initialize ResNet50 with pre-trained ImageNet weights
- Replace the final classification layer (1000 classes → 101 classes)
- Train for 10 epochs with Adam optimizer
- Unfreeze and fine-tune top layers after epoch 3
- Save the best-performing model checkpoint

**Training Details:**
- Initial learning rate: 0.001
- Reduced to 0.0001 during fine-tuning
- Batch size: 32
- Data augmentation applied: RandomResizedCrop, RandomHorizontalFlip, ColorJitter, RandomRotation

### 5. Model Evaluation

Generate evaluation metrics on the validation set:

```bash
python src/evaluate.py
```

This creates `results/metrics.json` with:
- Overall accuracy
- Weighted precision
- Weighted recall
- Confusion matrix

## API Usage

### Running Locally

Start the API server:

```bash
python src/api.py
```

Or using uvicorn directly:

```bash
uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

### API Endpoints

#### Health Check
```http
GET /health
```

**Response (200 OK):**
```json
{
  "status": "ok"
}
```

#### Make Prediction
```http
POST /predict
Content-Type: multipart/form-data

file: <image_file>
```

**Success Response (200 OK):**
```json
{
  "predicted_class": "accordion",
  "confidence": 0.9876
}
```

**Error Responses:**

No file uploaded (400 Bad Request):
```json
{
  "error": "No file provided"
}
```

Invalid file format (422 Unprocessable Entity):
```json
{
  "error": "Invalid file format. Allowed formats: .jpg, .jpeg, .png, .gif, .bmp"
}
```

Corrupted image (400 Bad Request):
```json
{
  "error": "Uploaded file is not a valid image"
}
```

#### Get Classes
```http
GET /classes
```

**Response (200 OK):**
```json
{
  "classes": ["accordion", "airplanes", "anchor", ...],
  "num_classes": 101
}
```

### Example Usage with cURL

```bash
# Health check
curl http://localhost:8000/health

# Make prediction
curl -X POST -F "file=@path/to/image.jpg" http://localhost:8000/predict

# Get available classes
curl http://localhost:8000/classes
```

### Example Usage with Python

```python
import requests
from pathlib import Path

# Make prediction
files = {'file': open('image.jpg', 'rb')}
response = requests.post('http://localhost:8000/predict', files=files)

if response.status_code == 200:
    result = response.json()
    print(f"Predicted class: {result['predicted_class']}")
    print(f"Confidence: {result['confidence']:.2%}")
else:
    print(f"Error: {response.json()['error']}")
```

## Docker Deployment

### Build and Run with Docker Compose

```bash
# Create .env file if not exists
cp .env.example .env

# Build and start the container
docker-compose up --build

# Check if service is healthy
docker-compose ps

# Stop the service
docker-compose down
```

The API will be accessible at `http://localhost:8000`

### Environment Variables

Edit `.env` file to customize the deployment:

```env
# Port configuration
API_PORT=8000

# Model path (inside container)
MODEL_PATH=model/image_classifier.pth

# Training parameters
BATCH_SIZE=32
EPOCHS=10
LEARNING_RATE=0.001

# Data paths
DATA_PATH=data
TRAIN_DATA_PATH=data/train
VAL_DATA_PATH=data/val

# Model configuration
NUM_CLASSES=101
MODEL_NAME=resnet50
IMAGE_SIZE=224
```

## Model Architecture

### Transfer Learning Strategy

1. **Pre-trained Base**: ResNet50 trained on ImageNet (1.2M images, 1000 classes)
2. **Architecture**: Convolutional base + classification head
3. **Fine-tuning Steps**:
   - Freeze all convolutional layers initially
   - Train only the new classification head for 3 epochs
   - Unfreeze top 6 layers and fine-tune with lower learning rate
   - This prevents overfitting while leveraging pre-trained features

### Why ResNet50?

- **Accuracy**: Excellent performance on image classification
- **Speed**: ResNet's skip connections enable training of very deep networks
- **Pre-training**: ImageNet weights provide strong initialization
- **Inference**: ~100 ms per image on CPU, much faster on GPU
- **Memory**: Manageable model size (~100MB)

### Data Augmentation

Applied to training data only:

1. **RandomResizedCrop**: Mimics objects at different scales and positions
2. **RandomHorizontalFlip**: Data augmentation for symmetry
3. **ColorJitter**: Robustness to lighting variations
4. **RandomRotation**: Small rotations for robustness

## Performance Metrics

The `results/metrics.json` file contains:

```json
{
  "accuracy": 0.8743,
  "precision_weighted": 0.8756,
  "recall_weighted": 0.8743,
  "confusion_matrix": [[...], [...], ...]
}
```

### Interpretation

- **Accuracy**: Percentage of correct predictions
- **Precision (weighted)**: Accuracy of positive predictions per class
- **Recall (weighted)**: Percentage of actual positives identified per class
- **Confusion Matrix**: NxN matrix showing prediction distribution per class

### Expected Performance

With Caltech-101 dataset and 10 epochs of training:
- Typical accuracy: 85-90%
- Training time: 30-60 minutes (GPU), 2-4 hours (CPU)

## Hyperparameter Tuning

### Key Parameters to Adjust

1. **Learning Rate**: Controls training step size
   - Default: 0.001 (initial), 0.0001 (fine-tuning)
   - Adjust in `.env` file

2. **Batch Size**: Number of images per training step
   - Default: 32
   - Increase for more stable gradients (requires more GPU memory)

3. **Epochs**: Number of training iterations
   - Default: 10
   - More epochs improve accuracy but risk overfitting

4. **Unfreeze Schedule**: When to unfreeze layers
   - Default: After 3 epochs
   - Modify in `src/train.py` (line ~171)

### Tuning Tips

- Start with default values
- Monitor val_acc vs train_acc to detect overfitting
- Increase learning rate if accuracy plateaus
- Decrease learning rate if training becomes unstable
- More data reduces need for aggressive augmentation

## Troubleshooting

### Issue: "CUDA out of memory" error
**Solution**: Reduce BATCH_SIZE in .env or use CPU training

### Issue: Low model accuracy
**Solutions**:
- Increase EPOCHS
- Try different LEARNING_RATE values
- Check if data preprocessing completed correctly
- Ensure images are properly formatted

### Issue: Docker build fails
**Solution**: Verify all required files exist and dependencies are compatible

### Issue: API won't start
**Solution**: 
- Check if port 8000 is available
- Verify MODEL_PATH points to existing model file
- Check logs: `docker-compose logs api`

## Testing (Optional)

A test suite can be created to validate:
- Data preprocessing
- Model loading and inference
- API endpoints
- Error handling

Create tests in the `tests/` directory using pytest:

```bash
pip install pytest
pytest tests/
```

## Future Improvements

1. **Model Selection**: Experiment with MobileNetV2, EfficientNet for speed/accuracy tradeoff
2. **Advanced Augmentation**: Use AutoAugment, RandAugment for better performance
3. **Ensemble Methods**: Combine multiple models for higher accuracy
4. **Web UI**: Add Streamlit or Gradio frontend for easier interaction
5. **Model Versioning**: Track model versions and performance history
6. **Distributed Training**: Use PyTorch Lightning for multi-GPU training
7. **ONNX Export**: Export model to ONNX format for cross-platform deployment

## Model Size and Storage

- Model file: ~100-120 MB (ResNet50)
- If the model file is too large for Git:
  1. Use Git LFS (Large File Storage):
     ```bash
     git lfs install
     git lfs track "*.pth"
     git add model/image_classifier.pth
     ```
  2. Or upload to cloud storage (Google Drive, AWS S3) and provide download instructions

## License

This project is provided as an educational resource.

## References

- ResNet: [Deep Residual Learning for Image Recognition](https://arxiv.org/abs/1512.03385)
- Caltech-101: [Learning Object Categories](https://www.kaggle.com/datasets/caltech101)
- Transfer Learning: [A Survey on Transfer Learning](https://ieeexplore.ieee.org/document/5288526)
- PyTorch: [https://pytorch.org](https://pytorch.org)
- FastAPI: [https://fastapi.tiangolo.com](https://fastapi.tiangolo.com)

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review the API documentation at `/docs` (Swagger UI)
3. Check Docker logs: `docker-compose logs -f api`
4. Verify all configuration in `.env` file
