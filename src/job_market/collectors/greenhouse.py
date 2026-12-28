import sys
import os
import httpx

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from job_market.db import engine
from job_market.models import RawJob

load_dotenv()

API_URL = os.environ["GREENHOUSE_JOBS_API"]

def fetch_jobs(board: str) -> list[dict]:
    response = httpx.get(API_URL.format(board=board), params={"content": "true"}, timeout=30)

    response.raise_for_status()
    return response.json()["jobs"]

def save_jobs(jobs: list[dict]) -> int:
    inserted = 0
    with Session(engine) as session, session.begin():
        for job in jobs:
            statement = (
                insert(RawJob)
                .values(source="greenhouse", external_id=str(job["id"]), payload=job)
                .on_conflict_do_nothing()
                .returning(RawJob.id)
            )

            if session.execute(statement).first():
                inserted += 1
    
    return inserted

if __name__ == "__main__":
    jobs = fetch_jobs(sys.argv[1])
    print(f"Fetched {len(jobs)}, inserted {save_jobs(jobs)} new")