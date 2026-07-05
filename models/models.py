"""
models/models.py — SQLAlchemy database models for AI Resume Analyzer
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """User model for authentication and profile management."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    # Relationship: one user → many analyses
    analyses = db.relationship("AnalysisHistory", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"


class AnalysisHistory(db.Model):
    """Stores every ATS analysis run by a user."""
    __tablename__ = "analysis_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)  # nullable for guest use
    resume_filename = db.Column(db.String(255), nullable=False)
    job_title = db.Column(db.String(200), nullable=True)
    job_description = db.Column(db.Text, nullable=False)
    resume_text = db.Column(db.Text, nullable=False)
    ats_score = db.Column(db.Float, nullable=False)
    matched_skills = db.Column(db.Text, nullable=True)   # JSON string
    missing_skills = db.Column(db.Text, nullable=True)   # JSON string
    all_resume_skills = db.Column(db.Text, nullable=True)  # JSON string
    suggestions = db.Column(db.Text, nullable=True)       # JSON string
    courses = db.Column(db.Text, nullable=True)            # JSON string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Analysis id={self.id} score={self.ats_score}>"


class SkillDatabase(db.Model):
    """Master list of known skills for NLP extraction."""
    __tablename__ = "skill_database"

    id = db.Column(db.Integer, primary_key=True)
    skill_name = db.Column(db.String(100), unique=True, nullable=False)
    category = db.Column(db.String(50), nullable=True)   # e.g. Programming, Cloud, Soft Skill
    aliases = db.Column(db.Text, nullable=True)           # comma-separated alternate names

    def __repr__(self):
        return f"<Skill {self.skill_name}>"
