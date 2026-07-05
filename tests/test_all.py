"""
tests/test_all.py — Complete test suite for AI Resume Analyzer.

Run with:  pytest tests/ -v
"""
import json
import io
import os
import sys
import pytest

# Make sure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from models.models import db as _db


# ── Fixtures ──────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def app():
    """Create test Flask application with in-memory SQLite."""
    test_app = create_app("development")
    test_app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
        "UPLOAD_FOLDER": "/tmp/test_uploads",
    })
    os.makedirs("/tmp/test_uploads", exist_ok=True)
    with test_app.app_context():
        _db.create_all()
        yield test_app
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def runner(app):
    return app.test_cli_runner()


# ── Sample data ───────────────────────────────────────────────────────────

SAMPLE_JD = """
We are looking for a Python Developer with experience in Flask, SQL, Machine Learning, 
Docker, and Git. The candidate should have knowledge of REST APIs, pandas, numpy, 
and scikit-learn. Agile experience preferred.
"""

SAMPLE_RESUME_TEXT = """
John Doe | john@example.com | LinkedIn | GitHub

EDUCATION
B.Tech Computer Science, XYZ University, 2024, CGPA: 8.5

SKILLS
Python, Flask, SQL, Git, pandas, numpy, REST API, JavaScript, HTML, CSS

EXPERIENCE
Python Developer Intern — ABC Corp (June 2023 – Aug 2023)
- Built REST APIs using Flask and SQLAlchemy
- Wrote SQL queries for data extraction

PROJECTS
Resume Analyzer: Built an NLP-based tool using Python and scikit-learn
"""


# ── Unit Tests: Skill Extractor ───────────────────────────────────────────

class TestSkillExtractor:

    def test_extract_basic_skills(self):
        from modules.skill_extractor import extract_skills
        skills = extract_skills("I know Python, Flask, and SQL.")
        assert "python" in skills
        assert "flask" in skills
        assert "sql" in skills

    def test_extract_multiword_skills(self):
        from modules.skill_extractor import extract_skills
        skills = extract_skills("Experience with machine learning and deep learning.")
        assert "machine learning" in skills
        assert "deep learning" in skills

    def test_alias_resolution(self):
        from modules.skill_extractor import extract_skills
        skills = extract_skills("Proficient in ML and DL techniques.")
        assert "machine learning" in skills
        assert "deep learning" in skills

    def test_empty_text(self):
        from modules.skill_extractor import extract_skills
        skills = extract_skills("")
        assert skills == []

    def test_no_skills_text(self):
        from modules.skill_extractor import extract_skills
        skills = extract_skills("The quick brown fox jumps over the lazy dog.")
        assert len(skills) == 0

    def test_case_insensitivity(self):
        from modules.skill_extractor import extract_skills
        skills = extract_skills("PYTHON and FLASK are great frameworks.")
        assert "python" in skills
        assert "flask" in skills

    def test_skill_category(self):
        from modules.skill_extractor import get_skill_category
        assert get_skill_category("python") == "Programming Languages"
        assert get_skill_category("docker") == "Cloud Devops"
        assert get_skill_category("unknownskill123") == "Other"


# ── Unit Tests: ATS Scorer ────────────────────────────────────────────────

class TestATSScorer:

    def test_perfect_match(self):
        from modules.ats_scorer import calculate_ats_score
        resume = ["python", "flask", "sql", "git"]
        jd     = ["python", "flask", "sql", "git"]
        result = calculate_ats_score("python flask sql git", "python flask sql git", resume, jd)
        assert result["score"] > 60
        assert result["matched_skills"] == resume
        assert result["missing_skills"] == []

    def test_no_match(self):
        from modules.ats_scorer import calculate_ats_score
        resume = ["javascript", "react"]
        jd     = ["python", "flask", "sql"]
        result = calculate_ats_score("javascript react", "python flask sql", resume, jd)
        assert result["matched_skills"] == []
        assert set(result["missing_skills"]) == {"python", "flask", "sql"}

    def test_partial_match(self):
        from modules.ats_scorer import calculate_ats_score
        resume = ["python", "sql"]
        jd     = ["python", "sql", "machine learning", "flask"]
        result = calculate_ats_score("python sql developer", "python sql machine learning flask", resume, jd)
        assert len(result["matched_skills"]) == 2
        assert len(result["missing_skills"]) == 2
        assert 0 < result["score"] < 100

    def test_score_bounds(self):
        from modules.ats_scorer import calculate_ats_score
        result = calculate_ats_score("", "", [], [])
        assert 0 <= result["score"] <= 100

    def test_breakdown_keys(self):
        from modules.ats_scorer import calculate_ats_score
        result = calculate_ats_score("python", "python flask", ["python"], ["python", "flask"])
        keys = result["breakdown"].keys()
        assert "skill_match" in keys
        assert "text_similarity" in keys
        assert "section_completeness" in keys
        assert "keyword_density" in keys


# ── Unit Tests: Recommender ───────────────────────────────────────────────

class TestRecommender:

    def test_course_recommendations(self):
        from modules.recommender import get_course_recommendations
        recs = get_course_recommendations(["python", "docker"])
        assert len(recs) == 2
        assert recs[0]["skill"] == "python"
        assert len(recs[0]["courses"]) > 0
        assert "url" in recs[0]["courses"][0]

    def test_unknown_skill_gets_fallback(self):
        from modules.recommender import get_course_recommendations
        recs = get_course_recommendations(["unknowntechnology999"])
        assert len(recs) == 1
        assert "coursera" in recs[0]["courses"][0]["url"].lower()

    def test_suggestions_generated(self):
        from modules.recommender import generate_suggestions
        missing = ["docker", "kubernetes"]
        suggestions = generate_suggestions(missing, 45.0, SAMPLE_RESUME_TEXT, {
            "skill_match": 15, "text_similarity": 10,
            "section_completeness": 15, "keyword_density": 5
        })
        assert len(suggestions) > 0
        assert any("docker" in s.lower() or "kubernetes" in s.lower() for s in suggestions)

    def test_high_score_suggestions(self):
        from modules.recommender import generate_suggestions
        suggestions = generate_suggestions([], 85.0, SAMPLE_RESUME_TEXT, {
            "skill_match": 38, "text_similarity": 20,
            "section_completeness": 18, "keyword_density": 12
        })
        assert any("🟢" in s or "strong" in s.lower() for s in suggestions)


# ── Integration Tests: Flask Routes ──────────────────────────────────────

class TestRoutes:

    def test_index_page(self, client):
        res = client.get('/')
        assert res.status_code == 200
        assert b'ResumeAI' in res.data or b'Resume' in res.data

    def test_analyze_page_get(self, client):
        res = client.get('/analyze')
        assert res.status_code == 200

    def test_history_page(self, client):
        res = client.get('/history')
        assert res.status_code == 200

    def test_analyze_no_file(self, client):
        res = client.post('/analyze', data={'jd_text': SAMPLE_JD}, content_type='multipart/form-data')
        assert res.status_code == 400
        data = json.loads(res.data)
        assert 'error' in data

    def test_analyze_no_jd(self, client):
        pdf_data = io.BytesIO(b'%PDF-1.4 fake content')
        res = client.post('/analyze',
            data={'resume': (pdf_data, 'test.pdf'), 'jd_text': ''},
            content_type='multipart/form-data')
        assert res.status_code == 400

    def test_analyze_invalid_extension(self, client):
        txt_data = io.BytesIO(b'plain text resume')
        res = client.post('/analyze',
            data={'resume': (txt_data, 'resume.txt'), 'jd_text': SAMPLE_JD},
            content_type='multipart/form-data')
        assert res.status_code == 400
        data = json.loads(res.data)
        assert 'PDF' in data['error']

    def test_404_handler(self, client):
        res = client.get('/this-page-does-not-exist-xyz')
        assert res.status_code == 404

    def test_api_skills_endpoint(self, client):
        res = client.get('/api/skills')
        assert res.status_code == 200
        data = json.loads(res.data)
        assert 'taxonomy' in data
        assert 'programming_languages' in data['taxonomy']

    def test_api_history_endpoint(self, client):
        res = client.get('/api/history')
        assert res.status_code == 200
        data = json.loads(res.data)
        assert 'items' in data

    def test_register_page(self, client):
        res = client.get('/auth/register')
        assert res.status_code == 200

    def test_login_page(self, client):
        res = client.get('/auth/login')
        assert res.status_code == 200


# ── Security Tests ────────────────────────────────────────────────────────

class TestSecurity:

    def test_path_traversal_blocked(self, client):
        """Ensure uploaded filenames are sanitized."""
        from utils.helpers import save_uploaded_file

        class FakeFile:
            filename = "../../../etc/passwd.pdf"
            def save(self, path):
                assert ".." not in path and "etc" not in path

        save_uploaded_file(FakeFile(), "/tmp/test_uploads")

    def test_xss_sanitized(self):
        from utils.helpers import sanitize_text_input
        malicious = "<script>alert('xss')</script>Python developer"
        result = sanitize_text_input(malicious)
        assert "<script>" not in result

    def test_text_truncated(self):
        from utils.helpers import sanitize_text_input
        long_text = "a" * 50000
        result = sanitize_text_input(long_text, max_length=20000)
        assert len(result) <= 20000

    def test_allowed_file_pdf(self):
        from utils.helpers import allowed_file
        assert allowed_file("resume.pdf") is True
        assert allowed_file("resume.PDF") is True

    def test_blocked_file_types(self):
        from utils.helpers import allowed_file
        for name in ["resume.exe", "script.js", "doc.docx", "image.jpg", "hack.php"]:
            assert allowed_file(name) is False, f"{name} should be blocked"


# ── Helper Utility Tests ──────────────────────────────────────────────────

class TestHelpers:

    def test_format_score_badge(self):
        from utils.helpers import format_score_badge
        assert format_score_badge(80)  == "success"
        assert format_score_badge(60)  == "warning"
        assert format_score_badge(55)  == "warning"
        assert format_score_badge(30)  == "danger"
        assert format_score_badge(0)   == "danger"

    def test_sanitize_strips_html(self):
        from utils.helpers import sanitize_text_input
        assert "<b>" not in sanitize_text_input("<b>bold</b>")

    def test_sanitize_empty(self):
        from utils.helpers import sanitize_text_input
        assert sanitize_text_input("") == ""
        assert sanitize_text_input(None) == ""
