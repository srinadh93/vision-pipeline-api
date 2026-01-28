"""
Training script for fine-tuning ResNet50 on Caltech-101 dataset.
Uses transfer learning with data augmentation.
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import models, transforms
from pathlib import Path
import os
from tqdm import tqdm
import json

from config import (
    TRAIN_DATA_PATH,
    VAL_DATA_PATH,
    MODEL_PATH,
    BATCH_SIZE,
    EPOCHS,
    LEARNING_RATE,
    DEVICE,
    MODEL_NAME,
    IMAGE_SIZE,
)


def get_data_transforms():
    """
    Define data augmentation and normalization transforms.
    Includes at least two random augmentation techniques for training data.
    """
    # Training transforms with augmentation
    train_transforms = transforms.Compose([
        transforms.RandomResizedCrop(IMAGE_SIZE, scale=(0.8, 1.0)),  # Augmentation 1
        transforms.RandomHorizontalFlip(p=0.5),  # Augmentation 2
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),  # Augmentation 3
        transforms.RandomRotation(15),  # Augmentation 4
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        ),
    ])
    
    # Validation transforms (no augmentation)
    val_transforms = transforms.Compose([
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        ),
    ])
    
    return train_transforms, val_transforms


def get_data_loaders(batch_size: int):
    """Load Caltech-101 dataset using ImageFolder."""
    from torchvision.datasets import ImageFolder
    
    train_transforms, val_transforms = get_data_transforms()
    
    # Load datasets
    train_dataset = ImageFolder(str(TRAIN_DATA_PATH), transform=train_transforms)
    val_dataset = ImageFolder(str(VAL_DATA_PATH), transform=val_transforms)
    
    # Create data loaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=4,
        pin_memory=True
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=4,
        pin_memory=True
    )
    
    return train_loader, val_loader, train_dataset.classes


def load_model(num_classes: int):
    """Load pre-trained ResNet50 and adapt for custom number of classes."""
    model = models.resnet50(pretrained=True)
    
    # Freeze all base layers initially
    for param in model.parameters():
        param.requires_grad = False
    
    # Replace the final classification layer
    num_features = model.fc.in_features
    model.fc = nn.Linear(num_features, num_classes)
    
    return model


def train_epoch(model, train_loader, criterion, optimizer, device):
    """Train for one epoch."""
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0
    
    pbar = tqdm(train_loader, desc="Training")
    for images, labels in pbar:
        images = images.to(device)
        labels = labels.to(device)
        
        # Forward pass
        outputs = model(images)
        loss = criterion(outputs, labels)
        
        # Backward pass
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        
        # Statistics
        running_loss += loss.item()
        _, predicted = torch.max(outputs.data, 1)
        total += labels.size(0)
        correct += (predicted == labels).sum().item()
        
        pbar.set_postfix({'loss': f'{loss.item():.4f}'})
    
    epoch_loss = running_loss / len(train_loader)
    epoch_acc = 100 * correct / total
    
    return epoch_loss, epoch_acc


def validate(model, val_loader, criterion, device):
    """Validate the model."""
    model.eval()
    running_loss = 0.0
    correct = 0
    total = 0
    
    with torch.no_grad():
        pbar = tqdm(val_loader, desc="Validating")
        for images, labels in pbar:
            images = images.to(device)
            labels = labels.to(device)
            
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            running_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
    
    epoch_loss = running_loss / len(val_loader)
    epoch_acc = 100 * correct / total
    
    return epoch_loss, epoch_acc


def unfreeze_top_layers(model, num_layers: int = 3):
    """Unfreeze top N layers for fine-tuning."""
    trainable = 0
    for i, (name, param) in enumerate(model.named_parameters()):
        if i >= len(list(model.named_parameters())) - num_layers:
            param.requires_grad = True
            trainable += 1
    print(f"Unfroze {trainable} layers for fine-tuning")


def train(num_epochs: int, batch_size: int, learning_rate: float):
    """Main training function."""
    # Create model directory
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Get data
    print("Loading data...")
    train_loader, val_loader, classes = get_data_loaders(batch_size)
    num_classes = len(classes)
    print(f"Found {num_classes} classes")
    
    # Load model
    print(f"Loading {MODEL_NAME} model...")
    model = load_model(num_classes)
    model = model.to(DEVICE)
    
    # Loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.fc.parameters(), lr=learning_rate)
    
    best_val_acc = 0.0
    training_history = {
        "train_loss": [],
        "train_acc": [],
        "val_loss": [],
        "val_acc": [],
    }
    
    # Training loop
    for epoch in range(num_epochs):
        print(f"\nEpoch [{epoch+1}/{num_epochs}]")
        
        # Unfreeze top layers for fine-tuning after first few epochs
        if epoch == 3:
            print("Unfreezing top layers for fine-tuning...")
            unfreeze_top_layers(model, num_layers=6)
            # Create new optimizer with all parameters
            optimizer = optim.Adam(
                [p for p in model.parameters() if p.requires_grad],
                lr=learning_rate * 0.1  # Lower learning rate for fine-tuning
            )
        
        train_loss, train_acc = train_epoch(model, train_loader, criterion, optimizer, DEVICE)
        val_loss, val_acc = validate(model, val_loader, criterion, DEVICE)
        
        print(f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.2f}%")
        print(f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.2f}%")
        
        training_history["train_loss"].append(train_loss)
        training_history["train_acc"].append(train_acc)
        training_history["val_loss"].append(val_loss)
        training_history["val_acc"].append(val_acc)
        
        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            print(f"Saving best model with val_acc: {val_acc:.2f}%")
            torch.save(model.state_dict(), str(MODEL_PATH))
            
            # Save class names
            class_file = MODEL_PATH.parent / "classes.txt"
            with open(class_file, "w") as f:
                for cls in classes:
                    f.write(f"{cls}\n")
    
    print(f"\nTraining complete! Best validation accuracy: {best_val_acc:.2f}%")
    print(f"Model saved to {MODEL_PATH}")
    
    return training_history


if __name__ == "__main__":
    print(f"Using device: {DEVICE}")
    print(f"Model: {MODEL_NAME}")
    print(f"Batch size: {BATCH_SIZE}")
    print(f"Learning rate: {LEARNING_RATE}")
    
    history = train(EPOCHS, BATCH_SIZE, LEARNING_RATE)
