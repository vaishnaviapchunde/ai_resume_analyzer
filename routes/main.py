"""
routes/main.py — Core page routes.
"""
import json
import os
from flask import (
    Blueprint, render_template, request, jsonify,
    current_app, redirect, url_for, flash,
)
from flask_login import current_user

from models.models import db, AnalysisHistory
from modules.pdf_extractor import extract_text_from_pdf
from modules.skill_extractor import extract_skills
from modules.ats_scorer import calculate_ats_score
from modules.recommender import get_course_recommendations, generate_suggestions
from utils.helpers import allowed_file, save_uploaded_file, sanitize_text_input, format_score_badge

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Landing page."""
    return render_template("index.html")


@main_bp.route("/analyze", methods=["GET"])
def analyze_page():
    """Resume analysis form."""
    return render_template("analyze.html")


@main_bp.route("/analyze", methods=["POST"])
def analyze():
    """
    Run the full ATS analysis pipeline.
    Accepts multipart/form-data with:
        resume   — PDF file
        jd_text  — Job description text
        job_title — (optional)
    Returns JSON result.
    """
    # ── Validate resume file ───────────────────────────────────────────────
    if "resume" not in request.files:
        return jsonify({"error": "No resume file provided."}), 400

    resume_file = request.files["resume"]
    if resume_file.filename == "":
        return jsonify({"error": "No file selected."}), 400

    if not allowed_file(resume_file.filename):
        return jsonify({"error": "Only PDF files are accepted."}), 400

    # ── Validate job description ───────────────────────────────────────────
    jd_text = request.form.get("jd_text", "").strip()
    if not jd_text:
        return jsonify({"error": "Job description is required."}), 400

    jd_text = sanitize_text_input(jd_text)
    job_title = sanitize_text_input(request.form.get("job_title", ""), max_length=200)

    # ── Save & extract resume ──────────────────────────────────────────────
    try:
        filename = save_uploaded_file(resume_file, current_app.config["UPLOAD_FOLDER"])
        filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        resume_text = extract_text_from_pdf(filepath)
    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception as e:
        current_app.logger.exception("PDF extraction failed")
        return jsonify({"error": "Failed to process the PDF. Please try another file."}), 500

    # ── Extract skills ─────────────────────────────────────────────────────
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)

    if not jd_skills:
        return jsonify({
            "error": "Could not identify any recognisable skills in the job description. "
                     "Please paste the full JD text."
        }), 422

    # ── ATS scoring ────────────────────────────────────────────────────────
    result = calculate_ats_score(resume_text, jd_text, resume_skills, jd_skills)

    # ── Recommendations ────────────────────────────────────────────────────
    courses = get_course_recommendations(result["missing_skills"])
    suggestions = generate_suggestions(
        result["missing_skills"], result["score"], resume_text, result["breakdown"]
    )

    # ── Persist to DB ──────────────────────────────────────────────────────
    try:
        history = AnalysisHistory(
            user_id=current_user.id if current_user.is_authenticated else None,
            resume_filename=filename,
            job_title=job_title or "Not specified",
            job_description=jd_text[:5000],
            resume_text=resume_text[:10000],
            ats_score=result["score"],
            matched_skills=json.dumps(result["matched_skills"]),
            missing_skills=json.dumps(result["missing_skills"]),
            all_resume_skills=json.dumps(resume_skills),
            suggestions=json.dumps(suggestions),
            courses=json.dumps(courses),
        )
        db.session.add(history)
        db.session.commit()
        analysis_id = history.id
    except Exception:
        current_app.logger.exception("DB save failed")
        analysis_id = None

    # ── Build response ─────────────────────────────────────────────────────
    return jsonify({
        "success": True,
        "analysis_id": analysis_id,
        "ats_score": result["score"],
        "score_badge": format_score_badge(result["score"]),
        "matched_skills": result["matched_skills"],
        "missing_skills": result["missing_skills"],
        "all_resume_skills": resume_skills,
        "breakdown": result["breakdown"],
        "suggestions": suggestions,
        "courses": courses,
        "job_title": job_title or "Not specified",
    })


@main_bp.route("/history")
def history():
    """Display all past analyses (for logged-in user or all if guest)."""
    if current_user.is_authenticated:
        analyses = (
            AnalysisHistory.query
            .filter_by(user_id=current_user.id)
            .order_by(AnalysisHistory.created_at.desc())
            .limit(50)
            .all()
        )
    else:
        analyses = (
            AnalysisHistory.query
            .order_by(AnalysisHistory.created_at.desc())
            .limit(20)
            .all()
        )
    return render_template("history.html", analyses=analyses)


@main_bp.route("/history/<int:analysis_id>")
def history_detail(analysis_id):
    """Detail page for a single analysis."""
    analysis = AnalysisHistory.query.get_or_404(analysis_id)
    # Parse JSON fields
    analysis.matched_skills_list = json.loads(analysis.matched_skills or "[]")
    analysis.missing_skills_list = json.loads(analysis.missing_skills or "[]")
    analysis.all_resume_skills_list = json.loads(analysis.all_resume_skills or "[]")
    analysis.suggestions_list = json.loads(analysis.suggestions or "[]")
    analysis.courses_list = json.loads(analysis.courses or "[]")
    analysis.score_badge = format_score_badge(analysis.ats_score)
    return render_template("history_detail.html", analysis=analysis)


@main_bp.route("/history/<int:analysis_id>/delete", methods=["POST"])
def delete_analysis(analysis_id):
    """Delete a history record."""
    analysis = AnalysisHistory.query.get_or_404(analysis_id)
    db.session.delete(analysis)
    db.session.commit()
    flash("Analysis deleted.", "info")
    return redirect(url_for("main.history"))
