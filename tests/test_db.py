from sqlalchemy import inspect

from job_market.db import engine

def test_raw_jobs_table_exists():
    assert inspect(engine).has_table("raw_jobs")