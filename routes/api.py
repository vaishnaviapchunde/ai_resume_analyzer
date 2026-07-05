"""
routes/api.py — RESTful JSON API endpoints.

All endpoints under /api/ prefix (registered in app.py).

Endpoints:
  GET  /api/skills           — Full skill taxonomy
  GET  /api/history          — User's analysis history as JSON
  GET  /api/history/<id>     — Single analysis as JSON
  DELETE /api/history/<id>   — Delete analysis
  POST /api/extract-text     — Extract text from uploaded PDF (no DB save)
"""
import json
import os
from flask import Blueprint, request, jsonify, current_app
from flask_login import current_user

from models.models import db, AnalysisHistory
from modules.pdf_extractor import extract_text_from_pdf
from modules.skill_extractor import SKILL_TAXONOMY, extract_skills
from utils.helpers import allowed_file, save_uploaded_file

api_bp = Blueprint("api", __name__)


@api_bp.route("/skills", methods=["GET"])
def skills():
    """Return the full skill taxonomy grouped by category."""
    return jsonify({"taxonomy": SKILL_TAXONOMY})


@api_bp.route("/extract-text", methods=["POST"])
def extract_text():
    """
    Quick endpoint: upload PDF → get back extracted text + skills.
    No DB save. Useful for live preview.
    """
    if "resume" not in request.files:
        return jsonify({"error": "No file provided."}), 400

    f = request.files["resume"]
    if not allowed_file(f.filename):
        return jsonify({"error": "Only PDF files are accepted."}), 400

    try:
        filename = save_uploaded_file(f, current_app.config["UPLOAD_FOLDER"])
        filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        text = extract_text_from_pdf(filepath)
        skills = extract_skills(text)
        return jsonify({"text": text[:3000], "skills": skills, "skill_count": len(skills)})
    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception:
        current_app.logger.exception("extract-text failed")
        return jsonify({"error": "Internal error during extraction."}), 500


@api_bp.route("/history", methods=["GET"])
def get_history():
    """Return history records as JSON (paginated)."""
    page = request.args.get("page", 1, type=int)
    per_page = 10

    query = AnalysisHistory.query
    if current_user.is_authenticated:
        query = query.filter_by(user_id=current_user.id)

    paginated = query.order_by(AnalysisHistory.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    items = [
        {
            "id": a.id,
            "job_title": a.job_title,
            "ats_score": a.ats_score,
            "resume_filename": a.resume_filename,
            "created_at": a.created_at.isoformat(),
        }
        for a in paginated.items
    ]
    return jsonify({"items": items, "total": paginated.total, "pages": paginated.pages, "page": page})


@api_bp.route("/history/<int:analysis_id>", methods=["GET"])
def get_analysis(analysis_id):
    """Return full analysis detail as JSON."""
    a = AnalysisHistory.query.get_or_404(analysis_id)
    return jsonify({
        "id": a.id,
        "job_title": a.job_title,
        "ats_score": a.ats_score,
        "resume_filename": a.resume_filename,
        "matched_skills": json.loads(a.matched_skills or "[]"),
        "missing_skills": json.loads(a.missing_skills or "[]"),
        "all_resume_skills": json.loads(a.all_resume_skills or "[]"),
        "suggestions": json.loads(a.suggestions or "[]"),
        "courses": json.loads(a.courses or "[]"),
        "created_at": a.created_at.isoformat(),
    })


@api_bp.route("/history/<int:analysis_id>", methods=["DELETE"])
def delete_analysis(analysis_id):
    """Delete an analysis record."""
    a = AnalysisHistory.query.get_or_404(analysis_id)
    db.session.delete(a)
    db.session.commit()
    return jsonify({"message": "Deleted successfully."})
