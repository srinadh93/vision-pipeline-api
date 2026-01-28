"""
FastAPI REST API for image classification prediction.
Provides /predict endpoint for inference and /health for health checks.
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import io
import os
from pathlib import Path
from typing import List

from config import (
    API_PORT,
    API_HOST,
    MODEL_PATH,
    DEVICE,
    IMAGE_SIZE,
)

# Initialize FastAPI app
app = FastAPI(title="Image Classification API", version="1.0.0")

# Global variables for model and classes
model = None
classes = None
device = DEVICE


def load_model_and_classes():
    """Load the trained model and class names."""
    global model, classes
    
    if not MODEL_PATH.exists():
        raise RuntimeError(f"Model not found at {MODEL_PATH}")
    
    # Load classes
    class_file = MODEL_PATH.parent / "classes.txt"
    if class_file.exists():
        with open(class_file, "r") as f:
            classes = [line.strip() for line in f.readlines()]
    else:
        # Default to Caltech-101 classes if file not found
        classes = [f"class_{i}" for i in range(101)]
    
    # Load model
    num_classes = len(classes)
    model = models.resnet50(pretrained=False)
    num_features = model.fc.in_features
    model.fc = nn.Linear(num_features, num_classes)
    
    # Load weights
    state_dict = torch.load(str(MODEL_PATH), map_location=device)
    model.load_state_dict(state_dict)
    model = model.to(device)
    model.eval()
    
    print(f"Model loaded successfully with {num_classes} classes")


def get_inference_transform():
    """Get inference transforms."""
    return transforms.Compose([
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        ),
    ])


def is_valid_image(file_content: bytes) -> bool:
    """Check if the uploaded file is a valid image."""
    valid_formats = {b'\xff\xd8\xff', b'\x89PNG', b'GIF8', b'BM'}  # JPEG, PNG, GIF, BMP
    return any(file_content.startswith(fmt) for fmt in valid_formats)


@app.on_event("startup")
async def startup_event():
    """Load model on startup."""
    try:
        load_model_and_classes()
    except Exception as e:
        print(f"Error loading model: {str(e)}")
        raise


@app.get("/health", tags=["Health"])
async def health():
    """Health check endpoint."""
    return {"status": "ok"}


@app.post("/predict", tags=["Prediction"])
async def predict(file: UploadFile = File(...)):
    """
    Predict image class.
    
    Parameters:
    - file: Image file (JPEG, PNG, GIF, BMP)
    
    Returns:
    - predicted_class: Name of the predicted class
    - confidence: Confidence score (0.0 to 1.0)
    """
    try:
        # Check if file is provided
        if not file:
            raise HTTPException(
                status_code=400,
                detail={"error": "No file provided"}
            )
        
        # Check file extension
        allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp'}
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=422,
                detail={"error": f"Invalid file format. Allowed formats: {', '.join(allowed_extensions)}"}
            )
        
        # Read file content
        content = await file.read()
        
        # Validate image format
        if not is_valid_image(content):
            raise HTTPException(
                status_code=400,
                detail={"error": "Uploaded file is not a valid image"}
            )
        
        # Open image
        try:
            image = Image.open(io.BytesIO(content)).convert('RGB')
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail={"error": f"Failed to process image: {str(e)}"}
            )
        
        # Preprocess image
        transform = get_inference_transform()
        image_tensor = transform(image).unsqueeze(0).to(device)
        
        # Make prediction
        with torch.no_grad():
            outputs = model(image_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            confidence, predicted_idx = torch.max(probabilities, 1)
        
        predicted_class = classes[predicted_idx.item()]
        confidence_score = float(confidence.item())
        
        return {
            "predicted_class": predicted_class,
            "confidence": confidence_score
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"error": f"Internal server error: {str(e)}"}
        )


@app.get("/classes", tags=["Info"])
async def get_classes():
    """Get list of all class names."""
    return {"classes": classes, "num_classes": len(classes)}


# For production, use:
# uvicorn api:app --host 0.0.0.0 --port 8000
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=API_HOST,
        port=API_PORT,
        log_level="info"
    )
