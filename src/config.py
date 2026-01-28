import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_PATH = Path(os.getenv("DATA_PATH", "data"))
TRAIN_DATA_PATH = Path(os.getenv("TRAIN_DATA_PATH", "data/train"))
VAL_DATA_PATH = Path(os.getenv("VAL_DATA_PATH", "data/val"))
MODEL_PATH = Path(os.getenv("MODEL_PATH", "model/image_classifier.pth"))
RESULTS_PATH = Path(os.getenv("RESULTS_PATH", "results"))

# API configuration
API_PORT = int(os.getenv("API_PORT", 8000))
API_HOST = os.getenv("API_HOST", "0.0.0.0")

# Training configuration
BATCH_SIZE = int(os.getenv("BATCH_SIZE", 32))
EPOCHS = int(os.getenv("EPOCHS", 10))
LEARNING_RATE = float(os.getenv("LEARNING_RATE", 0.001))
DEVICE = "cuda" if os.getenv("DEVICE", "cuda") == "cuda" else "cpu"

# Model configuration
NUM_CLASSES = int(os.getenv("NUM_CLASSES", 101))
MODEL_NAME = os.getenv("MODEL_NAME", "resnet50")
IMAGE_SIZE = int(os.getenv("IMAGE_SIZE", 224))

# Data preprocessing
TRAIN_VAL_SPLIT = float(os.getenv("TRAIN_VAL_SPLIT", 0.8))

# Caltech-101 dataset configuration
CALTECH101_URL = "http://www.vision.caltech.edu/Image_Datasets/Caltech101/101_ObjectCategories.tar.gz"
CALTECH101_EXTRACT_PATH = DATA_PATH / "caltech101_raw"
