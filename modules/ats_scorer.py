"""
modules/ats_scorer.py — ATS score calculation engine.

Scoring breakdown (100 points total):
  40 pts  — Skill keyword match  (matched / total JD skills)
  25 pts  — TF-IDF cosine similarity of resume vs JD text
  20 pts  — Section completeness (education, experience, projects, contact)
  15 pts  — Keyword density bonus (important JD terms appear multiple times)
"""
import re
import math
from collections import Counter


# ---------------------------------------------------------------------------
# Main scorer
# ---------------------------------------------------------------------------

def calculate_ats_score(
    resume_text: str,
    jd_text: str,
    resume_skills: list[str],
    jd_skills: list[str],
) -> dict:
    """
    Calculate a comprehensive ATS score.

    Returns a dict with:
        score          — float 0–100
        matched_skills — list of skills present in both resume and JD
        missing_skills — list of JD skills absent from resume
        breakdown      — dict showing sub-scores for transparency
    """
    # ── Component 1: Skill match (40 pts) ──────────────────────────────────
    matched = [s for s in jd_skills if s in set(resume_skills)]
    missing = [s for s in jd_skills if s not in set(resume_skills)]

    skill_score = 0.0
    if jd_skills:
        skill_score = (len(matched) / len(jd_skills)) * 40

    # ── Component 2: TF-IDF cosine similarity (25 pts) ─────────────────────
    similarity = _cosine_similarity(resume_text, jd_text)
    similarity_score = similarity * 25

    # ── Component 3: Section completeness (20 pts) ─────────────────────────
    section_score = _section_completeness(resume_text) * 20

    # ── Component 4: Keyword density (15 pts) ──────────────────────────────
    density_score = _keyword_density(resume_text, jd_skills) * 15

    total = round(skill_score + similarity_score + section_score + density_score, 1)
    total = min(max(total, 0.0), 100.0)

    return {
        "score": total,
        "matched_skills": matched,
        "missing_skills": missing,
        "breakdown": {
            "skill_match": round(skill_score, 1),
            "text_similarity": round(similarity_score, 1),
            "section_completeness": round(section_score, 1),
            "keyword_density": round(density_score, 1),
        },
    }


# ---------------------------------------------------------------------------
# Sub-scoring helpers
# ---------------------------------------------------------------------------

def _tokenize(text: str) -> list[str]:
    """Lowercase, remove punctuation, split into words. Remove stopwords."""
    STOPWORDS = {
        "the","a","an","and","or","but","in","on","at","to","for",
        "of","with","by","from","is","are","was","were","be","been",
        "have","has","had","will","would","could","should","may","might",
        "do","does","did","not","no","as","this","that","it","its",
        "we","our","you","your","they","their","he","she","his","her",
        "i","my","me","us","am","about","which","who","what","when",
        "where","how","all","also","more","can","just","than","then",
        "so","if","up","out","into","over","after","before","during",
    }
    words = re.findall(r"\b[a-z]{2,}\b", text.lower())
    return [w for w in words if w not in STOPWORDS]


def _tfidf_vector(tokens: list[str], all_terms: set[str]) -> dict[str, float]:
    """Simple TF-IDF vector (single document — IDF treated as 1)."""
    count = Counter(tokens)
    total = len(tokens) or 1
    return {term: count[term] / total for term in all_terms if term in count}


def _cosine_similarity(text1: str, text2: str) -> float:
    """Compute cosine similarity between two texts using bag-of-words."""
    t1 = _tokenize(text1)
    t2 = _tokenize(text2)
    vocab = set(t1) | set(t2)
    if not vocab:
        return 0.0
    v1 = _tfidf_vector(t1, vocab)
    v2 = _tfidf_vector(t2, vocab)
    dot = sum(v1.get(t, 0) * v2.get(t, 0) for t in vocab)
    mag1 = math.sqrt(sum(x ** 2 for x in v1.values()))
    mag2 = math.sqrt(sum(x ** 2 for x in v2.values()))
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return min(dot / (mag1 * mag2), 1.0)


def _section_completeness(text: str) -> float:
    """
    Check for presence of important resume sections.
    Returns a 0–1 completeness fraction.
    """
    sections = {
        "contact":    r"\b(email|phone|linkedin|github|contact)\b",
        "education":  r"\b(education|university|college|degree|b\.?tech|bachelor|master|phd)\b",
        "experience": r"\b(experience|internship|work|employment|project|projects)\b",
        "skills":     r"\b(skills|technologies|tools|competencies)\b",
    }
    text_lower = text.lower()
    found = sum(1 for pattern in sections.values() if re.search(pattern, text_lower))
    return found / len(sections)


def _keyword_density(resume_text: str, jd_skills: list[str]) -> float:
    """
    Reward resumes where important JD skills appear multiple times
    (shows depth of experience). Returns 0–1.
    """
    if not jd_skills:
        return 0.0
    text_lower = resume_text.lower()
    density_scores = []
    for skill in jd_skills:
        count = len(re.findall(r"\b" + re.escape(skill) + r"\b", text_lower))
        # Cap at 3 mentions for full credit
        density_scores.append(min(count / 3, 1.0))
    return sum(density_scores) / len(density_scores)
