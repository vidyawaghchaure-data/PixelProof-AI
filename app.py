import traceback
from pathlib import Path

from flask import Flask, jsonify, render_template

from config import BASE_DIR, Config  # also loads .env

PKG_DIR = BASE_DIR / "pixelproof"   # NOTE: package is NOT called "app" - that name clashed with app.py
TEMPLATES_DIR = PKG_DIR / "templates"
STATIC_DIR = PKG_DIR / "static"

for folder in (Config.UPLOAD_FOLDER, Config.REPORT_FOLDER, Config.MODEL_FOLDER, BASE_DIR / "data"):
    Path(folder).mkdir(parents=True, exist_ok=True)

app = Flask(__name__, template_folder=str(TEMPLATES_DIR), static_folder=str(STATIC_DIR))
app.config.from_object(Config)


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/dashboard")
def dashboard():
    return render_template("dashboard.html")


try:
    from pixelproof.routes.detection import detection_bp
    app.register_blueprint(detection_bp)
    print("[OK] Detection blueprint registered successfully.")
except Exception:
    print("[ERROR] Detection blueprint could not be registered.")
    traceback.print_exc()


@app.errorhandler(413)
def file_too_large(error):
    return jsonify(error="Uploaded file is too large. Maximum allowed size is 50 MB."), 413


if __name__ == "__main__":
    print("\nPixelProof AI running at http://127.0.0.1:5000\n")
    app.run(host="127.0.0.1", port=5000, debug=True)
