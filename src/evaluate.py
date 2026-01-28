"""
Evaluation script to compute metrics and save results.
Generates accuracy, precision, recall, and confusion matrix.
"""

import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import models, transforms
from torchvision.datasets import ImageFolder
from sklearn.metrics import accuracy_score, precision_score, recall_score, confusion_matrix
import json
from pathlib import Path
from tqdm import tqdm
import numpy as np

from config import (
    VAL_DATA_PATH,
    MODEL_PATH,
    RESULTS_PATH,
    BATCH_SIZE,
    DEVICE,
    MODEL_NAME,
    IMAGE_SIZE,
)


def get_val_transforms():
    """Get validation transforms (no augmentation)."""
    return transforms.Compose([
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        ),
    ])


def load_model(num_classes: int, model_path: Path):
    """Load trained model."""
    model = models.resnet50(pretrained=False)
    num_features = model.fc.in_features
    model.fc = nn.Linear(num_features, num_classes)
    
    # Load weights
    state_dict = torch.load(str(model_path), map_location=DEVICE)
    model.load_state_dict(state_dict)
    model = model.to(DEVICE)
    model.eval()
    
    return model


def load_classes(model_path: Path):
    """Load class names."""
    class_file = model_path.parent / "classes.txt"
    if class_file.exists():
        with open(class_file, "r") as f:
            classes = [line.strip() for line in f.readlines()]
        return classes
    return None


def evaluate(model, val_loader, classes=None):
    """Evaluate model and compute metrics."""
    all_preds = []
    all_labels = []
    
    print("Evaluating model...")
    with torch.no_grad():
        for images, labels in tqdm(val_loader, desc="Evaluation"):
            images = images.to(DEVICE)
            labels = labels.to(DEVICE)
            
            outputs = model(images)
            _, predicted = torch.max(outputs.data, 1)
            
            all_preds.extend(predicted.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())
    
    all_preds = np.array(all_preds)
    all_labels = np.array(all_labels)
    
    # Calculate metrics
    accuracy = accuracy_score(all_labels, all_preds)
    precision = precision_score(all_labels, all_preds, average='weighted', zero_division=0)
    recall = recall_score(all_labels, all_preds, average='weighted', zero_division=0)
    conf_matrix = confusion_matrix(all_labels, all_preds)
    
    return {
        "accuracy": float(accuracy),
        "precision_weighted": float(precision),
        "recall_weighted": float(recall),
        "confusion_matrix": conf_matrix.tolist(),
    }


def main():
    """Main evaluation pipeline."""
    # Create results directory
    RESULTS_PATH.mkdir(parents=True, exist_ok=True)
    
    # Check if model exists
    if not MODEL_PATH.exists():
        print(f"Error: Model not found at {MODEL_PATH}")
        print("Please train the model first using: python src/train.py")
        return
    
    # Load dataset
    print("Loading validation dataset...")
    val_transforms = get_val_transforms()
    val_dataset = ImageFolder(str(VAL_DATA_PATH), transform=val_transforms)
    classes = val_dataset.classes
    num_classes = len(classes)
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=4,
        pin_memory=True
    )
    
    print(f"Loaded {len(val_dataset)} validation images from {num_classes} classes")
    
    # Load model
    print(f"Loading model from {MODEL_PATH}...")
    model = load_model(num_classes, MODEL_PATH)
    
    # Evaluate
    metrics = evaluate(model, val_loader, classes)
    
    # Save results
    results_file = RESULTS_PATH / "metrics.json"
    with open(results_file, "w") as f:
        json.dump(metrics, f, indent=2)
    
    print(f"\nEvaluation Results:")
    print(f"  Accuracy: {metrics['accuracy']:.4f}")
    print(f"  Precision (weighted): {metrics['precision_weighted']:.4f}")
    print(f"  Recall (weighted): {metrics['recall_weighted']:.4f}")
    print(f"  Confusion Matrix Shape: {np.array(metrics['confusion_matrix']).shape}")
    
    print(f"\nMetrics saved to {results_file}")


if __name__ == "__main__":
    main()
