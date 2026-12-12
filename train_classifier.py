"""Train an accuracy-boosting classifier on YOUR dataset.

Folder layout:
    dataset/real/*.jpg|png     <- real photos
    dataset/fake/*.jpg|png     <- AI-generated images (Midjourney, SD, DALL-E, GAN faces ...)

Run:   python train_classifier.py dataset
Result: models/classifier.joblib  (the app picks it up automatically, no restart needed)

Free datasets: CIFAKE, 140k Real and Fake Faces, ArtiFact, GenImage (search on Kaggle / HuggingFace).
Use 1000+ images per class for good accuracy.
"""
import sys
from pathlib import Path

import joblib
import numpy as np
from PIL import Image
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score

from pixelproof.services.forensics import FEATURE_NAMES, analyze_pixels

EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def features(path):
    with Image.open(path) as im:
        rgb = np.array(im.convert("RGB"))
    raw = analyze_pixels(rgb)["raw"]
    return [raw.get(n, 0.0) for n in FEATURE_NAMES]


def main(root):
    X, y = [], []
    for label, folder in ((0, "real"), (1, "fake")):
        files = [p for p in (Path(root) / folder).rglob("*") if p.suffix.lower() in EXTS]
        print(f"{folder}: {len(files)} images")
        for i, p in enumerate(files, 1):
            try:
                X.append(features(p)); y.append(label)
            except Exception as e:
                print("skip", p.name, e)
            if i % 100 == 0:
                print(f"  {i}/{len(files)}")
    if len(set(y)) < 2 or len(y) < 40:
        sys.exit("Need both real/ and fake/ folders with at least ~20 images each.")
    clf = RandomForestClassifier(n_estimators=300, min_samples_leaf=2, class_weight="balanced",
                                 random_state=42, n_jobs=-1)
    acc = cross_val_score(clf, X, y, cv=5).mean()
    print(f"\n5-fold cross-validation accuracy: {acc*100:.1f}%")
    clf.fit(X, y)
    Path("models").mkdir(exist_ok=True)
    joblib.dump({"model": clf, "features": FEATURE_NAMES}, "models/classifier.joblib")
    print("Saved models/classifier.joblib")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dataset")
