import re

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from job_market.db import engine
from job_market.models import CleanSkill, JobSkill

SYNONYMS = {
    "api": "apis",
    "application programming interfaces": "apis",
    "artificial intelligence": "ai",
    "structured query language": "sql",
    "code reviews": "code review",
}
IGNORE = {
    "computer science", "physics", "mathematics", "engineering",
    "software engineering", "software development", "programming",
    "programming languages", "design", "english",
}

def normalize(skill: str) -> set[str]:
    # Protect "ci/cd" so the split below doesn't break it apart
    parts = re.split(r"[,/]", skill.replace("ci/cd", "cicd"))
    names = set()
    for part in parts:
        name = part.strip()
        if "cicd" in name or name in {"ci", "cd"}:
            name = "ci/cd"
        names.add(SYNONYMS.get(name, name))
    return {n for n in names if n and n not in IGNORE}

    return {n for n in names if n and n not in IGNORE}

def run() -> None:
    with Session(engine) as session, session.begin():
        rows = session.execute(select(JobSkill.job_id, JobSkill.skill))
        clean = {(job_id, name) for job_id, skill in rows for name in normalize(skill)}
        session.execute(delete(CleanSkill))
        session.add_all(CleanSkill(job_id=j, skill=s) for j, s in clean)

if __name__ == "__main__":
    run()
    print("Skills normalized")