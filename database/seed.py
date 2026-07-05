"""
database/seed.py — Seed the SkillDatabase table with the master skill list.

Run with:  python database/seed.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from models.models import db, SkillDatabase
from modules.skill_extractor import SKILL_TAXONOMY


def seed_skills():
    app = create_app("development")
    with app.app_context():
        db.create_all()
        count = 0
        for category, skills in SKILL_TAXONOMY.items():
            for skill in skills:
                if not SkillDatabase.query.filter_by(skill_name=skill).first():
                    entry = SkillDatabase(
                        skill_name=skill,
                        category=category.replace("_", " ").title(),
                    )
                    db.session.add(entry)
                    count += 1
        db.session.commit()
        print(f"✅ Seeded {count} new skills into the database.")


if __name__ == "__main__":
    seed_skills()
