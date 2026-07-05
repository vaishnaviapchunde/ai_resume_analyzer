"""
modules/recommender.py — Suggest improvements and online courses for missing skills.

Courses are curated from free/popular platforms (Coursera, edX, YouTube, freeCodeCamp).
Extend the COURSE_DB dict to add more mappings.
"""

# ---------------------------------------------------------------------------
# Course Database
# Maps skill → list of {title, platform, url, level}
# ---------------------------------------------------------------------------
COURSE_DB: dict[str, list[dict]] = {
    "python": [
        {"title": "Python for Everybody", "platform": "Coursera", "url": "https://www.coursera.org/specializations/python", "level": "Beginner"},
        {"title": "Automate the Boring Stuff with Python", "platform": "Free Book", "url": "https://automatetheboringstuff.com/", "level": "Beginner"},
    ],
    "machine learning": [
        {"title": "Machine Learning Specialization", "platform": "Coursera (Andrew Ng)", "url": "https://www.coursera.org/specializations/machine-learning-introduction", "level": "Intermediate"},
        {"title": "Practical Machine Learning", "platform": "fast.ai", "url": "https://www.fast.ai/", "level": "Intermediate"},
    ],
    "deep learning": [
        {"title": "Deep Learning Specialization", "platform": "Coursera (Andrew Ng)", "url": "https://www.coursera.org/specializations/deep-learning", "level": "Intermediate"},
    ],
    "sql": [
        {"title": "SQL for Data Science", "platform": "Coursera", "url": "https://www.coursera.org/learn/sql-for-data-science", "level": "Beginner"},
        {"title": "Mode SQL Tutorial", "platform": "Mode", "url": "https://mode.com/sql-tutorial/", "level": "Beginner"},
    ],
    "flask": [
        {"title": "Flask Mega-Tutorial", "platform": "Miguel Grinberg Blog", "url": "https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-i-hello-world", "level": "Intermediate"},
    ],
    "django": [
        {"title": "Django for Beginners", "platform": "Book / William Vincent", "url": "https://djangoforbeginners.com/", "level": "Beginner"},
        {"title": "Django Official Tutorial", "platform": "Django Docs", "url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/", "level": "Beginner"},
    ],
    "docker": [
        {"title": "Docker & Kubernetes: The Practical Guide", "platform": "Udemy", "url": "https://www.udemy.com/course/docker-kubernetes-the-practical-guide/", "level": "Intermediate"},
    ],
    "kubernetes": [
        {"title": "Kubernetes for Beginners", "platform": "freeCodeCamp / YouTube", "url": "https://www.youtube.com/watch?v=X48VuDVv0do", "level": "Intermediate"},
    ],
    "aws": [
        {"title": "AWS Cloud Practitioner Essentials", "platform": "AWS Training (Free)", "url": "https://aws.amazon.com/training/learn-about/cloud-practitioner/", "level": "Beginner"},
    ],
    "git": [
        {"title": "Git & GitHub Crash Course", "platform": "freeCodeCamp / YouTube", "url": "https://www.youtube.com/watch?v=RGOj5yH7evk", "level": "Beginner"},
    ],
    "javascript": [
        {"title": "JavaScript Algorithms and Data Structures", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/", "level": "Beginner"},
    ],
    "react": [
        {"title": "React - The Complete Guide", "platform": "Udemy", "url": "https://www.udemy.com/course/react-the-complete-guide-incl-redux/", "level": "Intermediate"},
    ],
    "reactjs": [
        {"title": "React - The Complete Guide", "platform": "Udemy", "url": "https://www.udemy.com/course/react-the-complete-guide-incl-redux/", "level": "Intermediate"},
    ],
    "data analysis": [
        {"title": "Data Analysis with Python", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn/data-analysis-with-python/", "level": "Beginner"},
    ],
    "pandas": [
        {"title": "Pandas Tutorial", "platform": "Kaggle", "url": "https://www.kaggle.com/learn/pandas", "level": "Beginner"},
    ],
    "nlp": [
        {"title": "NLP Specialization", "platform": "Coursera (DeepLearning.AI)", "url": "https://www.coursera.org/specializations/natural-language-processing", "level": "Advanced"},
    ],
    "natural language processing": [
        {"title": "NLP Specialization", "platform": "Coursera (DeepLearning.AI)", "url": "https://www.coursera.org/specializations/natural-language-processing", "level": "Advanced"},
    ],
    "tensorflow": [
        {"title": "TensorFlow Developer Certificate", "platform": "Coursera", "url": "https://www.coursera.org/professional-certificates/tensorflow-in-practice", "level": "Intermediate"},
    ],
    "pytorch": [
        {"title": "PyTorch for Deep Learning", "platform": "freeCodeCamp / YouTube", "url": "https://www.youtube.com/watch?v=GIsg-ZUy0MY", "level": "Intermediate"},
    ],
    "power bi": [
        {"title": "Microsoft Power BI Desktop for Business Intelligence", "platform": "Udemy", "url": "https://www.udemy.com/course/microsoft-power-bi-up-running-with-power-bi-desktop/", "level": "Beginner"},
    ],
    "tableau": [
        {"title": "Tableau Public Free Training", "platform": "Tableau", "url": "https://www.tableau.com/learn/training", "level": "Beginner"},
    ],
    "java": [
        {"title": "Java Programming Masterclass", "platform": "Udemy", "url": "https://www.udemy.com/course/java-the-complete-java-developer-course/", "level": "Beginner"},
    ],
    "c++": [
        {"title": "C++ Tutorial for Beginners", "platform": "freeCodeCamp / YouTube", "url": "https://www.youtube.com/watch?v=vLnPwxZdW4Y", "level": "Beginner"},
    ],
    "linux": [
        {"title": "The Linux Command Line", "platform": "Free Book", "url": "https://linuxcommand.org/tlcl.php", "level": "Beginner"},
    ],
    "agile": [
        {"title": "Agile with Atlassian Jira", "platform": "Coursera", "url": "https://www.coursera.org/learn/agile-atlassian-jira", "level": "Beginner"},
    ],
    "communication": [
        {"title": "Improving Communication Skills", "platform": "Coursera", "url": "https://www.coursera.org/learn/wharton-communication-skills", "level": "Beginner"},
    ],
}

# Generic fallback when no course is mapped
GENERIC_FALLBACK = {
    "title": "Search on Coursera / YouTube",
    "platform": "Multiple",
    "url": "https://www.coursera.org",
    "level": "Varies",
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_course_recommendations(missing_skills: list[str]) -> list[dict]:
    """
    For each missing skill return the best matching courses (max 2 per skill).

    Returns a list of dicts:
        skill    — the missing skill name
        courses  — list of course dicts [{title, platform, url, level}]
    """
    recs = []
    for skill in missing_skills:
        courses = COURSE_DB.get(skill.lower(), [GENERIC_FALLBACK])[:2]
        recs.append({"skill": skill, "courses": courses})
    return recs


def generate_suggestions(
    missing_skills: list[str],
    ats_score: float,
    resume_text: str,
    breakdown: dict,
) -> list[str]:
    """
    Generate a prioritised list of human-readable suggestions to improve the ATS score.
    """
    suggestions = []

    # Score-band preamble
    if ats_score < 40:
        suggestions.append(
            "🔴 Your ATS score is low. Significant gaps exist between your resume and this role. "
            "Focus on learning the missing skills and tailoring your resume language to match the JD."
        )
    elif ats_score < 65:
        suggestions.append(
            "🟡 Your ATS score is moderate. A few targeted improvements can make a big difference."
        )
    else:
        suggestions.append(
            "🟢 Strong ATS score! Fine-tune the points below to stand out even more."
        )

    # Missing skill suggestions
    if missing_skills:
        top_missing = missing_skills[:5]
        suggestions.append(
            f"📌 Add these high-priority skills to your resume (if you have them): "
            + ", ".join(f"**{s}**" for s in top_missing) + "."
        )

    # Section completeness
    import re
    text_lower = resume_text.lower()
    if not re.search(r"\b(email|phone|linkedin|github)\b", text_lower):
        suggestions.append("📞 Add clear contact information (email, phone, LinkedIn URL, GitHub).")
    if not re.search(r"\b(education|university|college|degree)\b", text_lower):
        suggestions.append("🎓 Add an Education section with your degree, institution, and CGPA.")
    if not re.search(r"\b(project|projects)\b", text_lower):
        suggestions.append("🛠 Add a Projects section — employers love to see real-world work.")
    if not re.search(r"\b(experience|internship|work)\b", text_lower):
        suggestions.append("💼 Include work experience or internships, even if brief or part-time.")

    # Keyword density
    if breakdown.get("keyword_density", 0) < 8:
        suggestions.append(
            "🔁 Use JD keywords naturally multiple times in different sections "
            "(Summary, Skills, Projects, Experience) to improve keyword density."
        )

    # Text similarity
    if breakdown.get("text_similarity", 0) < 10:
        suggestions.append(
            "📝 Tailor your resume summary/objective to mirror the language of this specific JD."
        )

    # Format suggestions
    suggestions.append("📄 Use a single-column, ATS-friendly layout. Avoid tables, columns, and graphics.")
    suggestions.append("🔤 Use standard section headings: 'Work Experience', 'Education', 'Skills', 'Projects'.")
    suggestions.append(
        "📊 Quantify achievements where possible: "
        "\"Improved model accuracy by 12%\" beats \"Worked on ML models\"."
    )

    return suggestions
