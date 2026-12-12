"""Self-test: generates sample files and runs the whole pipeline (no server needed).
Usage:  python test_detector.py
"""
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from pixelproof.services.forensics import analyze_file
from pixelproof.services.report import build_pdf

VIDEO_EXTS = {"mp4", "mov", "avi", "mkv", "webm"}


def make_samples(d: Path):
    from sklearn.datasets import load_sample_images
    photo = load_sample_images().images[0]                      # real JPEG photo bundled with scikit-learn
    Image.fromarray(photo).save(d / "real_photo.jpg", quality=92)

    # "AI-like": ultra smooth 1024x1024 render, no noise, with Stable-Diffusion style PNG metadata
    yy, xx = np.mgrid[0:1024, 0:1024]
    smooth = np.stack([127 + 100 * np.sin(xx / 170.0), 127 + 100 * np.cos(yy / 210.0),
                       127 + 100 * np.sin((xx + yy) / 260.0)], -1).astype(np.uint8)
    img = Image.fromarray(smooth)
    img.save(d / "smooth_no_meta.png")
    from PIL.PngImagePlugin import PngInfo
    meta = PngInfo(); meta.add_text("parameters", "a castle, Steps: 20, Sampler: Euler a, CFG scale: 7, Model: sdxl")
    img.save(d / "sd_with_meta.png", pnginfo=meta)

    # short video made of the real photo with slight motion
    h, w = photo.shape[:2]
    vw = cv2.VideoWriter(str(d / "clip.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 15, (w, h))
    for i in range(45):
        M = np.float32([[1, 0, i % 5], [0, 1, 0]])
        vw.write(cv2.warpAffine(cv2.cvtColor(photo, cv2.COLOR_RGB2BGR), M, (w, h)))
    vw.release()


def main():
    tmp = Path(tempfile.mkdtemp())
    make_samples(tmp)
    for name in ["real_photo.jpg", "smooth_no_meta.png", "sd_with_meta.png", "clip.mp4"]:
        out = tmp / ("out_" + name)
        res = analyze_file(tmp / name, out, name, VIDEO_EXTS)
        res["id"] = "test"
        build_pdf(res, out, out / "report.pdf")
        print(f"{name:20s} -> AI {res['ai_probability']:5.1f}%  | {res['verdict']}  | PDF {(out/'report.pdf').stat().st_size//1024} KB")
    print("\nAll pipeline stages (analysis + PDF) work.")


if __name__ == "__main__":
    main()
