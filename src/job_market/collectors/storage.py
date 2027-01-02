from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from job_market.db import engine
from job_market.models import RawJob

def save_jobs(source: str, jobs: list[dict]) -> int:
    inserted = 0
    with Session(engine) as session, session.begin():
        for job in jobs:
            statement = (
                insert(RawJob)
                .values(source=source, external_id=str(job["id"]), payload=job)
                .on_conflict_do_nothing()
                .returning(RawJob.id)
            )

            if session.execute(statement).first():
                inserted += 1
    
    return inserted