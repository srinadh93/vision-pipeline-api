# Quick Reference Card

## Installation & Setup (2 minutes)

```powershell
cd vision-pipeline-api
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

## Pipeline Execution

### 1. Download Data (30-45 min)
```powershell
python src/preprocess.py
```
**Output**: `data/train/` and `data/val/` with 101 classes

### 2. Train Model (2-4 hours)
```powershell
python src/train.py
```
**Output**: `model/image_classifier.pth`

### 3. Evaluate (5-10 min)
```powershell
python src/evaluate.py
```
**Output**: `results/metrics.json`

### 4. Start API
```powershell
python src/api.py
```
**Available**: http://localhost:8000

## API Quick Test

```powershell
# Health check
curl http://localhost:8000/health

# Make prediction
curl -X POST -F "file=@image.jpg" http://localhost:8000/predict

# View all classes
curl http://localhost:8000/classes

# Interactive docs
# Open: http://localhost:8000/docs
```

## Docker Deployment

```powershell
docker-compose up --build
# API at: http://localhost:8000
```

## File Locations

| What | Where |
|------|-------|
| Config | `src/config.py` |
| API | `src/api.py` |
| Training | `src/train.py` |
| Evaluation | `src/evaluate.py` |
| Data Download | `src/preprocess.py` |
| Model Weights | `model/image_classifier.pth` |
| Class Names | `model/classes.txt` |
| Metrics | `results/metrics.json` |
| Dependencies | `requirements.txt` |
| Environment | `.env` (created from `.env.example`) |

## Environment Variables

```env
API_PORT=8000                    # API server port
MODEL_PATH=model/image_classifier.pth  # Model file path
BATCH_SIZE=32                    # Training batch size
EPOCHS=10                        # Number of epochs
LEARNING_RATE=0.001             # Initial learning rate
```

## Expected Results

| Metric | Value |
|--------|-------|
| Classes | 101 |
| Training Images | ~3,030 |
| Validation Images | ~757 |
| Model Size | ~110 MB |
| Final Accuracy | 85-90% |
| Inference Speed (CPU) | 100-200ms |
| Inference Speed (GPU) | 10-20ms |

## Documentation

- **README.md** - Full guide
- **SETUP_GUIDE.md** - Step-by-step instructions
- **COMPLETION_SUMMARY.md** - Project overview
- **http://localhost:8000/docs** - Interactive API docs

## Verify Setup

```powershell
python test_setup.py
```

## Stop Everything

```powershell
# Stop API (if running)
# Press Ctrl+C in terminal

# Stop Docker
docker-compose down

# Deactivate environment
deactivate
```

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Module not found | `pip install -r requirements.txt` |
| Port already in use | Change API_PORT in .env |
| CUDA memory error | Reduce BATCH_SIZE |
| Model not found | Run `python src/train.py` first |

---

**Remember**: Each step depends on the previous one!
1. Preprocess → 2. Train → 3. Evaluate → 4. API
