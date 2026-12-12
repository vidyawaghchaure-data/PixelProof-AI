# PixelProof AI - Image Authenticity & Deepfake Detection

Upload an image or video -> get an **AI-generated / fake probability (%)**, a verdict, the evidence
(ELA map, noise map, frequency spectrum) and a downloadable **PDF forensic report**.

## Run

```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
python test_detector.py        # optional self-test (analysis + PDF)
python app.py                  # open http://127.0.0.1:5000
```

Pages: `/` analyze, `/dashboard` history. History is stored in SQLite (`data/pixelproof.db`),
so MySQL is **optional** (`python test_db.py` only tests your MySQL connection).

## How detection works
| Signal | What it catches |
|---|---|
| Metadata | Stable Diffusion/Midjourney/DALL-E/Firefly traces, prompts, C2PA, camera EXIF |
| Sensor noise | AI images lack real camera noise |
| Frequency spectrum | Up-sampling / generator grid artifacts |
| ELA | Edited / spliced regions |
| Texture | Over-smooth "plastic" areas |
| Face consistency | Face noise vs. background (face swap / generated face) |
| Resolution | Typical generator sizes (512, 768, 1024 ...) |
| Trained classifier | Optional - see below |
| Video | Up to 12 frames + temporal flicker check |

## Improve accuracy (recommended)
Heuristics alone are not 100% accurate on modern generators. Train the built-in classifier on your own data:
```bash
python train_classifier.py dataset      # dataset/real/*.jpg  and  dataset/fake/*.jpg
```
It creates `models/classifier.joblib`, which the app uses automatically.

Face detector: if the log says "Face detector not available", copy `haarcascade_frontalface_default.xml`
(from the OpenCV GitHub repo, data/haarcascades) into the `models/` folder.

## Structure
```
app.py  config.py  .env  train_classifier.py  test_detector.py  test_db.py
database/  db.py (MySQL)  store.py (SQLite history)
pixelproof/ routes/detection.py  services/forensics.py  services/report.py  templates/  static/
uploads/  reports/  models/  data/
```
