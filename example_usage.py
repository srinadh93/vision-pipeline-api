"""
Example script showing how to use the Image Classification API.

Run the API first:
    python src/api.py

Then run this script:
    python example_usage.py
"""

import requests
import json
from pathlib import Path
from typing import Dict, Tuple


class ImageClassifierClient:
    """Client for interacting with the Image Classification API."""
    
    def __init__(self, api_url: str = "http://localhost:8000"):
        """Initialize the client."""
        self.api_url = api_url.rstrip("/")
    
    def health_check(self) -> Dict:
        """Check if the API is healthy."""
        try:
            response = requests.get(f"{self.api_url}/health", timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ Health check failed: {e}")
            return None
    
    def predict(self, image_path: str) -> Tuple[str, float, bool]:
        """
        Predict the class of an image.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Tuple of (predicted_class, confidence, success)
        """
        try:
            if not Path(image_path).exists():
                print(f"❌ File not found: {image_path}")
                return None, 0.0, False
            
            with open(image_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(
                    f"{self.api_url}/predict",
                    files=files,
                    timeout=10
                )
            
            if response.status_code == 200:
                result = response.json()
                return (
                    result['predicted_class'],
                    result['confidence'],
                    True
                )
            else:
                error = response.json()
                print(f"❌ Prediction failed: {error.get('error', 'Unknown error')}")
                return None, 0.0, False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            return None, 0.0, False
    
    def get_classes(self) -> Dict:
        """Get list of available classes."""
        try:
            response = requests.get(f"{self.api_url}/classes", timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ Failed to get classes: {e}")
            return None
    
    def batch_predict(self, image_dir: str) -> list:
        """
        Predict on all images in a directory.
        
        Args:
            image_dir: Path to directory containing images
            
        Returns:
            List of predictions
        """
        results = []
        image_dir = Path(image_dir)
        
        if not image_dir.exists():
            print(f"❌ Directory not found: {image_dir}")
            return []
        
        image_files = list(image_dir.glob("*.jpg")) + \
                     list(image_dir.glob("*.jpeg")) + \
                     list(image_dir.glob("*.png"))
        
        print(f"Found {len(image_files)} images")
        
        for image_path in image_files:
            predicted_class, confidence, success = self.predict(str(image_path))
            
            result = {
                "image": image_path.name,
                "predicted_class": predicted_class,
                "confidence": confidence,
                "success": success
            }
            results.append(result)
            
            if success:
                print(f"✓ {image_path.name}: {predicted_class} ({confidence:.2%})")
            else:
                print(f"✗ {image_path.name}: Failed")
        
        return results


def example_basic_usage():
    """Example 1: Basic usage."""
    print("\n" + "="*60)
    print("Example 1: Basic Usage")
    print("="*60)
    
    client = ImageClassifierClient()
    
    # Check health
    print("\n1️⃣  Checking API health...")
    health = client.health_check()
    if health:
        print(f"✓ API is healthy: {health}")
    
    # Get available classes
    print("\n2️⃣  Getting available classes...")
    classes_info = client.get_classes()
    if classes_info:
        print(f"✓ Total classes: {classes_info['num_classes']}")
        print(f"✓ Sample classes: {classes_info['classes'][:5]}")


def example_single_prediction():
    """Example 2: Single image prediction."""
    print("\n" + "="*60)
    print("Example 2: Single Image Prediction")
    print("="*60)
    
    client = ImageClassifierClient()
    
    # Example image path (replace with your image)
    image_path = "sample_image.jpg"  # Change this to your image
    
    print(f"\n3️⃣  Predicting class for: {image_path}")
    
    if Path(image_path).exists():
        predicted_class, confidence, success = client.predict(image_path)
        
        if success:
            print(f"✓ Predicted class: {predicted_class}")
            print(f"✓ Confidence: {confidence:.2%}")
        else:
            print(f"✗ Prediction failed")
    else:
        print(f"ℹ  To test this, provide a valid image file")
        print(f"   Example: python example_usage.py path/to/image.jpg")


def example_batch_processing():
    """Example 3: Batch processing."""
    print("\n" + "="*60)
    print("Example 3: Batch Processing")
    print("="*60)
    
    client = ImageClassifierClient()
    
    # Example directory path (replace with your directory)
    image_dir = "test_images"  # Change this to your directory
    
    print(f"\n4️⃣  Batch predicting images in: {image_dir}")
    
    if Path(image_dir).exists():
        results = client.batch_predict(image_dir)
        
        # Calculate statistics
        successful = [r for r in results if r['success']]
        if successful:
            avg_confidence = sum(r['confidence'] for r in successful) / len(successful)
            print(f"\n✓ Success rate: {len(successful)}/{len(results)}")
            print(f"✓ Average confidence: {avg_confidence:.2%}")
    else:
        print(f"ℹ  Create a directory with images and update image_dir")


def example_error_handling():
    """Example 4: Error handling."""
    print("\n" + "="*60)
    print("Example 4: Error Handling")
    print("="*60)
    
    client = ImageClassifierClient()
    
    # Test 1: Non-existent file
    print("\n5️⃣  Testing error handling...")
    print("Test 1: Non-existent file")
    predicted_class, confidence, success = client.predict("nonexistent.jpg")
    if not success:
        print("✓ Correctly handled missing file")
    
    # Test 2: Invalid file type
    print("\nTest 2: Invalid file type (requires test file)")
    # Create a dummy text file for testing
    test_file = Path("test_file.txt")
    test_file.write_text("This is not an image")
    
    predicted_class, confidence, success = client.predict(str(test_file))
    if not success:
        print("✓ Correctly handled invalid file type")
    
    # Cleanup
    test_file.unlink()


def main():
    """Run all examples."""
    print("="*60)
    print("🖼️  Image Classification API - Usage Examples")
    print("="*60)
    
    print("\n📌 Make sure the API is running:")
    print("   python src/api.py")
    
    # Run examples
    try:
        example_basic_usage()
        example_single_prediction()
        example_batch_processing()
        example_error_handling()
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Could not connect to API")
        print("   Make sure the API is running: python src/api.py")
        return
    
    print("\n" + "="*60)
    print("✓ Examples completed!")
    print("="*60)
    
    print("\n📚 For more information:")
    print("   - API docs: http://localhost:8000/docs")
    print("   - README: README.md")
    print("   - Setup guide: SETUP_GUIDE.md")


if __name__ == "__main__":
    import sys
    
    # If image path provided as argument, predict on it
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        client = ImageClassifierClient()
        
        print(f"🔍 Predicting: {image_path}")
        predicted_class, confidence, success = client.predict(image_path)
        
        if success:
            print(f"\n✅ Predicted class: {predicted_class}")
            print(f"📊 Confidence: {confidence:.2%}")
        else:
            print(f"\n❌ Prediction failed")
    else:
        main()
