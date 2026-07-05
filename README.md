# 🤖 ResumeAI Pro — AI Resume Analyzer & ATS Score Checker

> **Built for B.Tech AI/DS students** to learn real-world full-stack AI development.  
> A production-ready project for internships, hackathons, and your LinkedIn portfolio.

---

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Folder Structure](#folder-structure)
4. [Database Schema](#database-schema)
5. [API Endpoints](#api-endpoints)
6. [Setup & Run Locally](#setup--run-locally)
7. [How the AI/NLP Works](#how-the-ainlp-works)
8. [ATS Scoring Algorithm](#ats-scoring-algorithm)
9. [Using Kaggle Datasets](#using-kaggle-datasets)
10. [Testing Strategy](#testing-strategy)
11. [Deployment Guide (Render/Railway)](#deployment-guide)
12. [Advanced Features Roadmap](#advanced-features-roadmap)
13. [Learning Notes for Students](#learning-notes-for-students)

---

## Project Overview

ResumeAI Pro analyzes a PDF resume against a job description and returns:
- **ATS Compatibility Score** (0–100)
- **Matched & Missing Skills**
- **Multi-factor Score Breakdown** (skill match, text similarity, section completeness, keyword density)
- **Personalized Improvement Suggestions**
- **Course Recommendations** for missing skills

### Tech Stack
| Layer | Technology |
|-------|-----------|
| Frontend | HTML5, CSS3, Bootstrap 5, JavaScript (Vanilla) |
| Backend | Python 3.11, Flask 3.0 |
| Database | SQLite (dev) → PostgreSQL (prod) |
| NLP | Custom keyword matcher + scikit-learn TF-IDF |
| PDF | pdfplumber |
| Auth | Flask-Login + Werkzeug password hashing |
| Deploy | Render / Railway / Gunicorn |

---

## Architecture

```
User Browser
     │
     ▼
  Flask App (app.py)
     │
  ┌──┴────────────────────────────────┐
  │  Routes (Blueprints)              │
  │  ├── main.py  (pages + /analyze)  │
  │  ├── auth.py  (login/register)    │
  │  └── api.py   (/api/* JSON)       │
  └──┬────────────────────────────────┘
     │
  ┌──┴────────────────────────────────┐
  │  Modules (AI Pipeline)            │
  │  ├── pdf_extractor.py             │
  │  ├── skill_extractor.py           │
  │  ├── ats_scorer.py                │
  │  └── recommender.py               │
  └──┬────────────────────────────────┘
     │
  SQLite / PostgreSQL Database
  (Users, AnalysisHistory, SkillDatabase)
```

**Request Flow for `/analyze` POST:**
1. Validate file (PDF only, ≤5 MB) + JD text
2. Save PDF with UUID-randomized filename
3. Extract text → `pdf_extractor.py`
4. Detect skills → `skill_extractor.py` (keyword matching + alias resolution)
5. Score → `ats_scorer.py` (4-component weighted score)
6. Recommend → `recommender.py` (courses + suggestions)
7. Save to DB → `AnalysisHistory`
8. Return JSON → JS renders results in-page

---

## Folder Structure

```
ai_resume_analyzer/
├── app.py                  ← Flask app factory
├── config.py               ← Configuration classes
├── wsgi.py                 ← Production WSGI entry point
├── requirements.txt        ← Python dependencies
├── Procfile                ← Heroku/Render process file
├── runtime.txt             ← Python version
├── .env                    ← Environment variables (never commit)
├── .gitignore
│
├── models/
│   ├── __init__.py
│   └── models.py           ← SQLAlchemy models (User, AnalysisHistory, SkillDatabase)
│
├── modules/                ← AI / NLP pipeline
│   ├── __init__.py
│   ├── pdf_extractor.py    ← pdfplumber text extraction
│   ├── skill_extractor.py  ← 200+ skill taxonomy + NLP matcher
│   ├── ats_scorer.py       ← Multi-factor ATS scoring engine
│   └── recommender.py      ← Course & improvement suggestions
│
├── routes/                 ← Flask blueprints
│   ├── __init__.py
│   ├── main.py             ← Core page routes
│   ├── auth.py             ← Login / register / logout
│   └── api.py              ← JSON API endpoints
│
├── utils/
│   ├── __init__.py
│   └── helpers.py          ← Security helpers, file utilities
│
├── database/
│   ├── schema.sql          ← Human-readable schema
│   └── seed.py             ← Seed skill database
│
├── static/
│   ├── css/
│   │   └── style.css       ← Full custom dark-theme CSS
│   ├── js/
│   │   ├── main.js         ← Shared JS utilities
│   │   └── analyze.js      ← Analysis page interactive logic
│   └── uploads/            ← User-uploaded PDFs (gitignored)
│
├── templates/
│   ├── base.html           ← Navbar, footer, flash messages
│   ├── index.html          ← Landing page
│   ├── analyze.html        ← Main tool page
│   ├── history.html        ← Analysis history list
│   ├── history_detail.html ← Single analysis detail
│   ├── 404.html
│   ├── 500.html
│   └── auth/
│       ├── login.html
│       └── register.html
│
└── tests/
    ├── __init__.py
    └── test_all.py         ← Full test suite (unit + integration + security)
```

---

## Database Schema

```sql
users
  id, username (unique), email (unique), password_hash,
  created_at, is_active

analysis_history
  id, user_id (FK→users), resume_filename, job_title,
  job_description, resume_text, ats_score,
  matched_skills (JSON), missing_skills (JSON),
  all_resume_skills (JSON), suggestions (JSON),
  courses (JSON), created_at

skill_database
  id, skill_name (unique), category, aliases
```

---

## API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/` | Landing page | No |
| GET | `/analyze` | Analysis form | No |
| POST | `/analyze` | Run analysis | No |
| GET | `/history` | History list | Optional |
| GET | `/history/<id>` | Analysis detail | No |
| POST | `/history/<id>/delete` | Delete analysis | No |
| GET | `/api/skills` | Skill taxonomy (JSON) | No |
| POST | `/api/extract-text` | PDF→text (JSON) | No |
| GET | `/api/history` | History (JSON, paginated) | No |
| GET | `/api/history/<id>` | Analysis JSON | No |
| DELETE | `/api/history/<id>` | Delete (JSON) | No |
| GET | `/auth/login` | Login page | No |
| POST | `/auth/login` | Login | No |
| GET | `/auth/register` | Register page | No |
| POST | `/auth/register` | Register | No |
| GET | `/auth/logout` | Logout | Yes |

---

## Setup & Run Locally

### Prerequisites
- Python 3.10+
- pip

### Step 1 — Clone & Virtual Environment
```bash
git clone <your-repo>
cd ai_resume_analyzer
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### Step 2 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Environment Variables
```bash
cp .env .env.local     # Edit SECRET_KEY in production
```

### Step 4 — Initialize Database
```bash
python -c "from app import create_app; from models.models import db; app=create_app(); app.app_context().push(); db.create_all(); print('DB created')"
python database/seed.py   # Seed skill taxonomy
```

### Step 5 — Run
```bash
python app.py
# OR
flask run
```

Visit: http://localhost:5000

### Step 6 — Run Tests
```bash
pytest tests/ -v
```

---

## How the AI/NLP Works

### Skill Extraction Pipeline

```
Raw PDF Text
     │
     ▼
_normalize() → lowercase, strip punctuation
     │
     ▼
Pass 1: Direct keyword matching against SKILL_TAXONOMY
  - 200+ skills organized in 9 categories
  - Sorted longest-first to catch multi-word skills first
  - e.g. "machine learning" matched before "learning"
     │
     ▼
Pass 2: Alias resolution
  - "ml" → "machine learning"
  - "k8s" → "kubernetes"
  - "js" → "javascript"
     │
     ▼
Deduplicated sorted list of canonical skill names
```

### Why not spaCy NER?

For skill extraction, **keyword matching outperforms NER** for technical terms because:
1. NER models don't know "FastAPI" vs "Flask" — they're both "products"
2. Curated taxonomy gives deterministic, explainable results
3. No model download required → easier deployment

You can ADD spaCy on top as an enhancement (see Advanced Features).

### TF-IDF Cosine Similarity (ATS Component 2)

```python
# Without sklearn library for transparency:
1. Tokenize both texts (lowercase, remove stopwords)
2. Build shared vocabulary
3. Compute TF (term frequency) vectors for each
4. Cosine similarity = dot(v1, v2) / (|v1| × |v2|)
```

This measures how semantically similar the overall texts are, not just skill keywords.

---

## ATS Scoring Algorithm

**Total: 100 points**

| Component | Max Points | How Calculated |
|-----------|-----------|----------------|
| Skill Match | 40 pts | `(matched / total_jd_skills) × 40` |
| Text Similarity | 25 pts | `cosine_similarity(resume, jd) × 25` |
| Section Completeness | 20 pts | Checks for contact/education/experience/skills sections |
| Keyword Density | 15 pts | JD skills appear 3+ times in resume = full credit |

**Example:**
```
JD Skills:  Python, SQL, Machine Learning, Flask, Git  (5 total)
Resume:     Python, SQL, Git  (3 matched)

Skill Match = (3/5) × 40 = 24 pts
Text Sim    = 0.65 × 25   = 16.25 pts
Sections    = 0.75 × 20   = 15 pts  (3/4 sections found)
Density     = 0.4  × 15   =  6 pts

ATS Score   = 61.25 → "Moderate Match"
```

---

## Using Kaggle Datasets

### Dataset 1: Resume Dataset
https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset

### Dataset 2: Job Description Dataset
https://www.kaggle.com/datasets/ravindrasinghrana/job-description-dataset

### Preprocessing Pipeline

```python
import pandas as pd
import re

# 1. Load
df_resume = pd.read_csv("Resume.csv")
df_jd = pd.read_csv("job_descriptions.csv")

# 2. Clean function
def clean_text(text):
    if pd.isna(text): return ""
    text = re.sub(r'<[^>]+>', ' ', text)          # Remove HTML
    text = re.sub(r'[^a-zA-Z0-9\s+./]', ' ', text) # Keep tech chars
    text = re.sub(r'\s+', ' ', text).strip()
    return text.lower()

df_resume['clean_resume'] = df_resume['Resume_str'].apply(clean_text)
df_jd['clean_jd']         = df_jd['Job Description'].apply(clean_text)

# 3. Extract skills per row
from modules.skill_extractor import extract_skills
df_resume['skills'] = df_resume['clean_resume'].apply(extract_skills)
df_jd['required_skills'] = df_jd['clean_jd'].apply(extract_skills)

# 4. Train Job Role Classifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

X = df_resume['clean_resume']
y = df_resume['Category']  # Job role column

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1,2), stop_words='english')
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec  = vectorizer.transform(X_test)

clf = LogisticRegression(max_iter=1000, C=1.0)
clf.fit(X_train_vec, y_train)

print(classification_report(y_test, clf.predict(X_test_vec)))

# 5. Save model
joblib.dump(vectorizer, 'models/tfidf_vectorizer.pkl')
joblib.dump(clf, 'models/role_classifier.pkl')

# 6. Predict job role for a new resume
def predict_job_role(resume_text: str) -> str:
    vec = joblib.load('models/tfidf_vectorizer.pkl')
    clf = joblib.load('models/role_classifier.pkl')
    return clf.predict(vec.transform([resume_text]))[0]
```

**Typical Accuracy:** 85–92% on clean resume datasets.

---

## Testing Strategy

```bash
# Run all tests
pytest tests/ -v

# Run only unit tests
pytest tests/ -v -k "TestSkill or TestATS or TestRecommender"

# Run integration tests
pytest tests/ -v -k "TestRoutes"

# Run security tests
pytest tests/ -v -k "TestSecurity"

# Coverage report
pytest tests/ --cov=. --cov-report=html
open htmlcov/index.html
```

**Test Categories:**
- **Unit Tests**: Each module function in isolation
- **Integration Tests**: Flask routes with test client
- **Security Tests**: Path traversal, XSS, file type validation
- **Edge Cases**: Empty input, giant input, no-skill JDs

---

## Deployment Guide

### Option A — Render.com (Recommended for Students, Free Tier)

1. Push code to GitHub
2. Go to https://render.com → New Web Service
3. Connect your GitHub repo
4. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn wsgi:application`
   - **Environment Variables:**
     - `SECRET_KEY` = (generate a random 32-char string)
     - `FLASK_ENV` = `production`
     - `DATABASE_URL` = (add a free PostgreSQL on Render)
5. Deploy → your app is live!

### Option B — Railway.app

1. `railway login` (CLI)
2. `railway init` in project folder
3. `railway up`
4. Set env vars in Railway dashboard
5. Done!

### Production Checklist
- [ ] `DEBUG=False` in production config
- [ ] Strong `SECRET_KEY` (not the default)
- [ ] PostgreSQL instead of SQLite
- [ ] `UPLOAD_FOLDER` points to persistent storage (or use S3)
- [ ] HTTPS enabled (automatic on Render/Railway)
- [ ] File size limit enforced (5 MB)
- [ ] Gunicorn with 2+ workers

---

## Advanced Features Roadmap

### Phase 2 — Semantic Matching (BERT / Sentence Transformers)

```python
# Install: pip install sentence-transformers
from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer('all-MiniLM-L6-v2')

def semantic_similarity(resume: str, jd: str) -> float:
    emb_resume = model.encode(resume, convert_to_tensor=True)
    emb_jd     = model.encode(jd, convert_to_tensor=True)
    return float(util.cos_sim(emb_resume, emb_jd))
```

**Why it's better:** "Experience with neural networks" matches "deep learning" even without keyword overlap. Understands context, not just words.

### Phase 3 — Resume Ranking System

```python
# Rank multiple resumes against one JD
def rank_resumes(resumes: list[str], jd: str) -> list[dict]:
    scored = []
    for resume in resumes:
        resume_skills = extract_skills(resume)
        jd_skills     = extract_skills(jd)
        result = calculate_ats_score(resume, jd, resume_skills, jd_skills)
        scored.append({"resume": resume[:100], "score": result["score"]})
    return sorted(scored, key=lambda x: x["score"], reverse=True)
```

### Phase 4 — Interview Question Generator

```python
# Use Anthropic/OpenAI API
import anthropic

client = anthropic.Anthropic(api_key="your-key")

def generate_interview_questions(job_title: str, missing_skills: list) -> str:
    prompt = f"""
    Generate 5 technical interview questions for a {job_title} role.
    Focus on these skills the candidate needs to improve: {', '.join(missing_skills)}.
    Format as numbered list with expected answer hints.
    """
    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text
```

### Phase 5 — Admin Dashboard

```python
@admin_bp.route("/admin/stats")
@login_required
def admin_stats():
    # Require admin role check
    stats = {
        "total_analyses": AnalysisHistory.query.count(),
        "avg_score": db.session.query(func.avg(AnalysisHistory.ats_score)).scalar(),
        "top_missing_skills": get_top_missing_skills(),
        "daily_usage": get_daily_usage_last_30_days(),
    }
    return render_template("admin/dashboard.html", stats=stats)
```

---

## Learning Notes for Students

### Why This Project is Gold for Your Resume

1. **Full-stack**: You built frontend + backend + database + AI pipeline
2. **Real NLP**: Not a tutorial — you understand skill extraction, TF-IDF, cosine similarity
3. **Production patterns**: Blueprints, factory pattern, config classes, error handling
4. **Security**: File validation, input sanitization, password hashing, UUID filenames
5. **Testing**: Unit + integration + security tests = shows professionalism

### Key Concepts You've Learned

| Concept | Where Used |
|---------|-----------|
| Flask Blueprints | routes/main.py, routes/auth.py, routes/api.py |
| SQLAlchemy ORM | models/models.py |
| Flask-Login | auth.py + base template |
| TF-IDF | ats_scorer.py → _cosine_similarity() |
| Regex NLP | skill_extractor.py |
| File Security | utils/helpers.py |
| RESTful APIs | routes/api.py |
| JS Fetch API | static/js/analyze.js |
| SVG Animation | analyze.html → score ring |
| pytest | tests/test_all.py |

### What to Say in Interviews

> *"I built an AI-powered resume analyzer that extracts skills using NLP, computes a 4-component ATS compatibility score using TF-IDF cosine similarity and keyword matching, and stores analysis history in a relational database. The Flask backend follows a blueprint architecture with proper security practices like UUID file naming, input sanitization, and Werkzeug password hashing."*

### Next Level: Make It Shine on LinkedIn

1. Record a 90-second Loom demo video
2. Deploy to Render (free tier) and share the live URL
3. Write a detailed LinkedIn post about the technical decisions you made
4. Add it to GitHub with this README

---

## License

MIT License — Free to use, modify, and distribute for educational purposes.

---

*Built with ❤️ as a complete learning project for AI & Data Science students.*
