"""
Data preprocessing and augmentation script for Caltech-101 dataset.
Downloads, extracts, and organizes the dataset into train/val directories.
"""

import os
import shutil
import tarfile
import urllib.request
from pathlib import Path
from sklearn.model_selection import train_test_split
from tqdm import tqdm
from config import (
    DATA_PATH,
    CALTECH101_URL,
    CALTECH101_EXTRACT_PATH,
    TRAIN_DATA_PATH,
    VAL_DATA_PATH,
    TRAIN_VAL_SPLIT,
)


def download_file(url: str, output_path: str):
    """Download a file from a URL with progress bar."""
    print(f"Downloading from {url}...")
    
    def download_progress(block_num, block_size, total_size):
        downloaded = block_num * block_size
        percent = min(downloaded * 100 / total_size, 100)
        pbar.update(block_size)
    
    # Get file size for progress bar
    response = urllib.request.urlopen(url)
    total_size = int(response.headers.get('content-length', 0))
    
    with tqdm(total=total_size, unit='B', unit_scale=True, desc="Downloading") as pbar:
        urllib.request.urlretrieve(url, output_path, reporthook=download_progress)
    
    print(f"Downloaded to {output_path}")


def extract_tar_gz(tar_path: Path, extract_to: Path):
    """Extract tar.gz file."""
    print(f"Extracting {tar_path}...")
    with tarfile.open(tar_path, 'r:gz') as tar:
        tar.extractall(path=extract_to)
    print(f"Extracted to {extract_to}")


def organize_dataset(source_path: Path, train_path: Path, val_path: Path, train_ratio: float = 0.8):
    """
    Organize Caltech-101 dataset into train/val directories.
    """
    # Create output directories
    train_path.mkdir(parents=True, exist_ok=True)
    val_path.mkdir(parents=True, exist_ok=True)
    
    # Get all class directories
    class_dirs = [d for d in source_path.iterdir() if d.is_dir() and d.name != "BACKGROUND_Google"]
    
    print(f"Found {len(class_dirs)} classes")
    
    for class_dir in tqdm(class_dirs, desc="Organizing classes"):
        class_name = class_dir.name
        
        # Get all images in the class
        images = [f for f in class_dir.iterdir() if f.is_file() and f.suffix.lower() in ['.jpg', '.jpeg', '.png']]
        
        if len(images) == 0:
            continue
        
        # Split into train and val
        train_images, val_images = train_test_split(
            images, 
            train_size=train_ratio, 
            random_state=42
        )
        
        # Create class directories
        train_class_path = train_path / class_name
        val_class_path = val_path / class_name
        train_class_path.mkdir(exist_ok=True)
        val_class_path.mkdir(exist_ok=True)
        
        # Copy training images
        for img in train_images:
            shutil.copy(img, train_class_path / img.name)
        
        # Copy validation images
        for img in val_images:
            shutil.copy(img, val_class_path / img.name)
    
    print("Dataset organization complete")


def verify_dataset_structure(data_path: Path) -> dict:
    """Verify and report dataset structure."""
    train_path = data_path / "train"
    val_path = data_path / "val"
    
    stats = {
        "num_train_classes": 0,
        "num_val_classes": 0,
        "train_images": 0,
        "val_images": 0,
    }
    
    if train_path.exists():
        train_classes = [d for d in train_path.iterdir() if d.is_dir()]
        stats["num_train_classes"] = len(train_classes)
        stats["train_images"] = sum(len([f for f in c.iterdir() if f.is_file()]) for c in train_classes)
    
    if val_path.exists():
        val_classes = [d for d in val_path.iterdir() if d.is_dir()]
        stats["num_val_classes"] = len(val_classes)
        stats["val_images"] = sum(len([f for f in c.iterdir() if f.is_file()]) for c in val_classes)
    
    return stats


def main():
    """Main preprocessing pipeline."""
    # Create data directory
    DATA_PATH.mkdir(parents=True, exist_ok=True)
    
    # Check if data already exists
    if (TRAIN_DATA_PATH / "BACKGROUND_Google").exists() or len(list(TRAIN_DATA_PATH.glob("*"))) > 0:
        print("Dataset already exists. Verifying structure...")
        stats = verify_dataset_structure(DATA_PATH)
        print(f"\nDataset Statistics:")
        print(f"  Train classes: {stats['num_train_classes']}")
        print(f"  Train images: {stats['train_images']}")
        print(f"  Val classes: {stats['num_val_classes']}")
        print(f"  Val images: {stats['val_images']}")
        return
    
    # Download dataset
    tar_path = DATA_PATH / "101_ObjectCategories.tar.gz"
    if not tar_path.exists():
        download_file(CALTECH101_URL, str(tar_path))
    
    # Extract dataset
    if not CALTECH101_EXTRACT_PATH.exists():
        extract_tar_gz(tar_path, CALTECH101_EXTRACT_PATH)
    
    # Find the extracted directory (it contains 101_ObjectCategories folder)
    extracted_dir = CALTECH101_EXTRACT_PATH / "101_ObjectCategories"
    
    # Organize into train/val
    print("Organizing dataset into train/val split...")
    organize_dataset(extracted_dir, TRAIN_DATA_PATH, VAL_DATA_PATH, train_ratio=TRAIN_VAL_SPLIT)
    
    # Verify
    print("\nVerifying dataset structure...")
    stats = verify_dataset_structure(DATA_PATH)
    print(f"\nDataset Statistics:")
    print(f"  Train classes: {stats['num_train_classes']}")
    print(f"  Train images: {stats['train_images']}")
    print(f"  Val classes: {stats['num_val_classes']}")
    print(f"  Val images: {stats['val_images']}")
    
    # Clean up tar file (optional)
    print(f"\nPreprocessing complete! Data saved to {DATA_PATH}")


if __name__ == "__main__":
    main()
