"""
Simple test to verify project setup and components.
Run with: python test_setup.py
"""

import sys
from pathlib import Path
import importlib.util

def check_directories():
    """Verify all required directories exist."""
    print("\n📁 Checking directories...")
    required_dirs = [
        "data", "model", "results", "src", "tests"
    ]
    
    all_exist = True
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        exists = dir_path.exists()
        status = "✓" if exists else "✗"
        print(f"  {status} {dir_name}/")
        if not exists:
            all_exist = False
    
    return all_exist


def check_files():
    """Verify all required files exist."""
    print("\n📄 Checking files...")
    required_files = [
        "README.md",
        "requirements.txt",
        ".env.example",
        "Dockerfile",
        "docker-compose.yml",
        ".gitignore",
        "src/__init__.py",
        "src/config.py",
        "src/api.py",
        "src/train.py",
        "src/evaluate.py",
        "src/preprocess.py",
    ]
    
    all_exist = True
    for file_name in required_files:
        file_path = Path(file_name)
        exists = file_path.exists()
        status = "✓" if exists else "✗"
        print(f"  {status} {file_name}")
        if not exists:
            all_exist = False
    
    return all_exist


def check_dependencies():
    """Check if key dependencies can be imported."""
    print("\n📦 Checking dependencies...")
    dependencies = {
        "torch": "PyTorch",
        "torchvision": "torchvision",
        "fastapi": "FastAPI",
        "uvicorn": "Uvicorn",
        "pydantic": "Pydantic",
        "sklearn": "scikit-learn",
        "PIL": "Pillow",
    }
    
    all_available = True
    for module_name, display_name in dependencies.items():
        try:
            module = __import__(module_name)
            version = getattr(module, '__version__', 'installed')
            print(f"  ✓ {display_name} ({version})")
        except ImportError:
            print(f"  ✗ {display_name} - NOT INSTALLED")
            all_available = False
    
    return all_available


def check_config():
    """Verify config.py can be imported."""
    print("\n⚙️  Checking configuration...")
    try:
        spec = importlib.util.spec_from_file_location("config", "src/config.py")
        config = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(config)
        
        # Check key attributes
        attrs = ["API_PORT", "BATCH_SIZE", "EPOCHS", "MODEL_PATH"]
        all_ok = True
        for attr in attrs:
            has_attr = hasattr(config, attr)
            status = "✓" if has_attr else "✗"
            print(f"  {status} {attr}")
            if not has_attr:
                all_ok = False
        
        return all_ok
    except Exception as e:
        print(f"  ✗ Error loading config: {e}")
        return False


def check_env():
    """Check if .env.example exists and is readable."""
    print("\n🔐 Checking environment configuration...")
    env_file = Path(".env.example")
    
    if env_file.exists():
        print(f"  ✓ .env.example exists")
        
        # Check required variables
        with open(env_file, "r") as f:
            content = f.read()
        
        required_vars = ["API_PORT", "MODEL_PATH", "BATCH_SIZE", "EPOCHS"]
        all_found = True
        for var in required_vars:
            found = var in content
            status = "✓" if found else "✗"
            print(f"  {status} {var}")
            if not found:
                all_found = False
        
        return all_found
    else:
        print(f"  ✗ .env.example not found")
        return False


def main():
    """Run all checks."""
    print("=" * 50)
    print("Vision Pipeline API - Setup Verification")
    print("=" * 50)
    
    results = {
        "Directories": check_directories(),
        "Files": check_files(),
        "Dependencies": check_dependencies(),
        "Configuration": check_config(),
        "Environment": check_env(),
    }
    
    print("\n" + "=" * 50)
    print("Summary")
    print("=" * 50)
    
    for check_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {check_name}")
    
    all_pass = all(results.values())
    
    print("\n" + "=" * 50)
    if all_pass:
        print("✓ All checks passed! You're ready to start.")
        print("\nNext steps:")
        print("1. Create .env from .env.example: copy .env.example .env")
        print("2. Run preprocessing: python src/preprocess.py")
        print("3. Train the model: python src/train.py")
        print("4. Evaluate: python src/evaluate.py")
        print("5. Start API: python src/api.py")
        print("\nFor detailed instructions, see: SETUP_GUIDE.md")
    else:
        print("✗ Some checks failed. Please review the output above.")
        print("\nTo install missing dependencies:")
        print("  pip install -r requirements.txt")
        return 1
    
    print("=" * 50)
    return 0


if __name__ == "__main__":
    sys.exit(main())
