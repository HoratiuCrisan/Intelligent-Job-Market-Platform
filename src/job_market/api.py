from fastapi import FastAPI
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from job_market.db import engine
from job_market.models import CleanSkill

app = FastAPI()

@app.get("/skills/top")
def top_skills(limit: int = 20):
    query = (
        select(CleanSkill.skill, func.count().label("jobs"))
        .group_by(CleanSkill.skill)
        .order_by(func.count().desc())
        .limit(limit)
    )

    with Session(engine) as session:
        return [dict(row) for row in session.execute(query).mappings()]