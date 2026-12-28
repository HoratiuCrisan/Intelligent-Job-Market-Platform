import sys
import os
import httpx

from sqlalchemy.dialects.postgresql import insert
from dotenv import load_dotenv

from job_market.collectors.storage import save_jobs

load_dotenv()

API_URL = os.environ["GREENHOUSE_JOBS_API"]

def fetch_jobs(board: str) -> list[dict]:
    response = httpx.get(API_URL.format(board=board), params={"content": "true"}, timeout=30)

    response.raise_for_status()
    return response.json()["jobs"]
    

if __name__ == "__main__":
    jobs = fetch_jobs(sys.argv[1])
    print(f"Fetched {len(jobs)}, inserted {save_jobs(jobs)} new")