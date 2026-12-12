import traceback
import uuid
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request, send_from_directory
from werkzeug.utils import secure_filename

from database import store
from pixelproof.services.forensics import analyze_file
from pixelproof.services.report import build_pdf

detection_bp = Blueprint("detection", __name__)


def _urls(result):
    rid = result["id"]
    result["files"] = {k: f"/api/report/{rid}/file/{v}" for k, v in result.get("artifacts", {}).items()}
    result["pdf_url"] = f"/api/report/{rid}/pdf"
    return result


@detection_bp.post("/api/analyze")
def analyze():
    cfg = current_app.config
    f = request.files.get("file")
    if not f or not f.filename:
        return jsonify(error="No file uploaded."), 400

    ext = Path(f.filename).suffix.lower().lstrip(".")
    if ext not in cfg["ALLOWED_EXTENSIONS"]:
        return jsonify(error=f"Unsupported file type '.{ext}'. Allowed: "
                             + ", ".join(sorted(cfg["ALLOWED_EXTENSIONS"]))), 400

    rid = uuid.uuid4().hex[:12]
    safe = secure_filename(f.filename) or f"upload.{ext}"
    path = Path(cfg["UPLOAD_FOLDER"]) / f"{rid}_{safe}"
    out_dir = Path(cfg["REPORT_FOLDER"]) / rid
    out_dir.mkdir(parents=True, exist_ok=True)
    f.save(path)

    try:
        result = analyze_file(path, out_dir, f.filename, cfg["VIDEO_EXTENSIONS"])
        result["id"] = rid
        build_pdf(result, out_dir, out_dir / "report.pdf")
        store.save(result)
    except Exception as exc:  # show a clean message, log the details
        traceback.print_exc()
        return jsonify(error=f"Analysis failed: {exc}"), 500
    return jsonify(_urls(result))


@detection_bp.get("/api/result/<rid>")
def result(rid):
    data = store.get(rid)
    if not data:
        return jsonify(error="Result not found."), 404
    return jsonify(_urls(data))


@detection_bp.get("/api/report/<rid>/pdf")
def report_pdf(rid):
    folder = Path(current_app.config["REPORT_FOLDER"]) / secure_filename(rid)
    if not (folder / "report.pdf").exists():
        return jsonify(error="Report not found."), 404
    return send_from_directory(folder, "report.pdf", as_attachment=True,
                               download_name=f"PixelProof_Report_{rid}.pdf")


@detection_bp.get("/api/report/<rid>/file/<name>")
def report_file(rid, name):
    folder = Path(current_app.config["REPORT_FOLDER"]) / secure_filename(rid)
    return send_from_directory(folder, secure_filename(name))


@detection_bp.get("/api/history")
def history():
    return jsonify(items=store.list_recent(), stats=store.stats())


@detection_bp.delete("/api/history/<rid>")
def delete_history(rid):
    import shutil
    store.delete(rid)
    shutil.rmtree(Path(current_app.config["REPORT_FOLDER"]) / secure_filename(rid), ignore_errors=True)
    for p in Path(current_app.config["UPLOAD_FOLDER"]).glob(f"{secure_filename(rid)}_*"):
        p.unlink(missing_ok=True)
    return jsonify(ok=True)


@detection_bp.get("/health")
def health():
    return jsonify(status="ok")
