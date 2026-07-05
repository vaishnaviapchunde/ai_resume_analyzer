"""
app.py — Main Flask application for AI Resume Analyzer & ATS Score Checker.

Routes:
  GET  /                   — Landing page
  GET  /analyze            — Analysis form page
  POST /analyze            — Run analysis, return JSON
  GET  /history            — Analysis history
  GET  /history/<id>       — Detail view for one analysis
  DELETE /history/<id>     — Delete an analysis
  GET  /api/skills         — Return full skill taxonomy (JSON)
  POST /api/extract-text   — Extract text from PDF (JSON)
"""
import os
import json
import logging
from datetime import datetime

from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, flash, abort,
)
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.exceptions import RequestEntityTooLarge

from config import config
from models.models import db, User, AnalysisHistory
from modules.pdf_extractor import extract_text_from_pdf
from modules.skill_extractor import extract_skills, SKILL_TAXONOMY
from modules.ats_scorer import calculate_ats_score
from modules.recommender import get_course_recommendations, generate_suggestions
from utils.helpers import allowed_file, save_uploaded_file, sanitize_text_input, format_score_badge

# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------

def create_app(config_name: str = "default") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Ensure upload folder exists
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Init extensions
    db.init_app(app)
    login_manager = LoginManager(app)
    login_manager.login_view = "auth.login"

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    # Create tables
    with app.app_context():
        db.create_all()

    # Error handlers
    @app.errorhandler(413)
    @app.errorhandler(RequestEntityTooLarge)
    def file_too_large(e):
        return jsonify({"error": "File too large. Maximum size is 5 MB."}), 413

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        logging.exception("Internal server error")
        return render_template("500.html"), 500

    return app


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app = create_app("development")
    app.run(debug=True, port=5000)
