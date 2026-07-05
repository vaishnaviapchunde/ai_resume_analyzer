"""
modules/skill_extractor.py — NLP-powered skill extraction from resume/JD text.

Strategy:
1. Keyword matching against a curated master skill list.
2. spaCy NER for additional entity detection (PRODUCT, ORG, GPE can catch tech names).
3. Noun-phrase chunking for multi-word skills (e.g. "machine learning").
"""
import re
import string

# ---------------------------------------------------------------------------
# Master Skill Taxonomy
# Extend this list freely — it is your primary knowledge base.
# ---------------------------------------------------------------------------
SKILL_TAXONOMY = {
    # ── Programming Languages ──────────────────────────────────────────────
    "programming_languages": [
        "python", "java", "javascript", "typescript", "c", "c++", "c#",
        "r", "go", "golang", "rust", "kotlin", "swift", "scala", "ruby",
        "php", "perl", "matlab", "bash", "shell", "powershell",
    ],
    # ── Web & Frontend ─────────────────────────────────────────────────────
    "web_frontend": [
        "html", "css", "react", "reactjs", "angular", "vue", "vuejs",
        "nextjs", "nuxtjs", "bootstrap", "tailwind", "tailwindcss",
        "jquery", "sass", "less", "webpack", "vite",
    ],
    # ── Backend & Frameworks ───────────────────────────────────────────────
    "backend_frameworks": [
        "flask", "django", "fastapi", "express", "expressjs", "spring",
        "springboot", "nodejs", "laravel", "rails", "asp.net",
    ],
    # ── Databases ──────────────────────────────────────────────────────────
    "databases": [
        "sql", "mysql", "postgresql", "sqlite", "mongodb", "redis",
        "cassandra", "oracle", "mssql", "dynamodb", "firebase",
        "elasticsearch", "neo4j",
    ],
    # ── Cloud & DevOps ─────────────────────────────────────────────────────
    "cloud_devops": [
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes",
        "jenkins", "ci/cd", "terraform", "ansible", "linux", "git",
        "github", "gitlab", "bitbucket", "nginx", "apache",
    ],
    # ── Data Science & ML ──────────────────────────────────────────────────
    "data_ml": [
        "machine learning", "deep learning", "neural network", "nlp",
        "natural language processing", "computer vision", "data analysis",
        "data science", "statistics", "pandas", "numpy", "matplotlib",
        "seaborn", "scikit-learn", "sklearn", "tensorflow", "keras",
        "pytorch", "xgboost", "lightgbm", "opencv", "hugging face",
        "transformers", "bert", "gpt", "llm", "rag",
    ],
    # ── Data Engineering ───────────────────────────────────────────────────
    "data_engineering": [
        "spark", "hadoop", "kafka", "airflow", "dbt", "snowflake",
        "bigquery", "redshift", "etl", "data pipeline", "data warehouse",
        "tableau", "power bi", "looker",
    ],
    # ── Tools & Practices ──────────────────────────────────────────────────
    "tools_practices": [
        "agile", "scrum", "jira", "confluence", "postman", "swagger",
        "rest api", "graphql", "microservices", "tdd", "unit testing",
        "pytest", "junit", "selenium", "api testing",
    ],
    # ── Soft Skills ────────────────────────────────────────────────────────
    "soft_skills": [
        "communication", "leadership", "teamwork", "problem solving",
        "critical thinking", "time management", "project management",
        "collaboration", "adaptability", "presentation",
    ],
}

# Flat set of all skills (lowercase) for fast lookup
ALL_SKILLS_FLAT: set = {
    skill
    for skills in SKILL_TAXONOMY.values()
    for skill in skills
}

# Alias map: alternate spellings → canonical form
ALIASES: dict[str, str] = {
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "ml": "machine learning",
    "dl": "deep learning",
    "cv": "computer vision",
    "sklearn": "scikit-learn",
    "postgres": "postgresql",
    "k8s": "kubernetes",
    "tf": "tensorflow",
    "gcp": "google cloud",
    "node": "nodejs",
    "react.js": "reactjs",
    "vue.js": "vuejs",
    "next.js": "nextjs",
    "spring boot": "springboot",
    "power bi": "power bi",
    "ci cd": "ci/cd",
    "ci/cd": "ci/cd",
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_skills(text: str) -> list[str]:
    """
    Extract all recognisable skills from a block of text.

    Returns a deduplicated, sorted list of lowercase canonical skill names.
    """
    text_lower = _normalize(text)
    found: set[str] = set()

    # Pass 1 — direct multi-word skill matching (longest first to avoid partial hits)
    sorted_skills = sorted(ALL_SKILLS_FLAT, key=len, reverse=True)
    for skill in sorted_skills:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text_lower):
            found.add(skill)

    # Pass 2 — alias resolution
    for alias, canonical in ALIASES.items():
        pattern = r"\b" + re.escape(alias) + r"\b"
        if re.search(pattern, text_lower):
            found.add(canonical)

    return sorted(found)


def get_skill_category(skill: str) -> str:
    """Return the taxonomy category for a given skill, or 'other'."""
    skill_lower = skill.lower()
    for category, skills in SKILL_TAXONOMY.items():
        if skill_lower in skills:
            return category.replace("_", " ").title()
    return "Other"


def _normalize(text: str) -> str:
    """Lowercase and lightly clean text for matching."""
    text = text.lower()
    # Replace punctuation that breaks word boundaries (except / and .)
    text = text.replace("\n", " ").replace("\t", " ")
    text = re.sub(r"[^\w\s./+-]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()
