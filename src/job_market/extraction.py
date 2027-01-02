import re
import sys
import os

from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from transformers import pipeline

from dotenv import load_dotenv

from job_market.db import engine
from job_market.models import Job, JobSkill

load_dotenv()

MODEL = os.environ["JOB_EXTRACTION_MODEL"]

def extract_skills(text: str, tagger) -> set[str]:
    sentences = [s[:1000] for s in re.split(r"(?<=[.!?;])\s+|\n", text) if s.strip()]
    skills = set()

    for sentence, items in zip(sentences, tagger(sentences, batch_size=16)):
        spans = []
        for item in items:
            joins = spans and item["entity_group"].startswith("I")
            if joins and item["start"] - spans[-1][1] <= 1:
                spans[-1][1] = item["end"]
            else:
                spans.append([item["start"], item["end"]])

        for start, end in spans:
            skill = sentence[start:end].strip(" .,;:()").lower()
            if 1 < len(skill) <= 60:
                skills.add(skill)

    return skills

def run(preview: int | None = None) -> None:
    tagger = pipeline("token-classification", model=MODEL, aggregation_strategy="first")
    with Session(engine, expire_on_commit=False) as session:
        query = select(Job).order_by(Job.id)
        if preview is None:
            query = query.where(Job.id.not_in(select(JobSkill.job_id)))
        jobs = session.scalars(query.limit(preview)).all()

        for number, job in enumerate(jobs, start=1):
            skills = extract_skills(f"{job.title}.\n{job.description}", tagger)
            company = job.company.lower()
            skills = {
                s for s in skills
                if company not in s and not s.startswith("-")
                and s not in {"in", "up", "modern", "bounded", "unit"}
            }
            if preview:
                print(job.title, "->", sorted(skills), "\n")
            else:
                session.add_all(JobSkill(job_id=job.id, skill=s) for s in skills)
                session.commit()
                print(f"{number}/{len(jobs)}", flush=True)
        
if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else None)