import os
import sys
import httpx

from dotenv import load_dotenv

from job_market.collectors.storage import save_jobs

load_dotenv()

API_URL = os.environ["LEVER_JOBS_API"]

def fetch_jobs(site: str) -> list[dict]:
    response = httpx.get(API_URL.format(site=site), params={"mode": "json"}, timeout=30)
    response.raise_for_status()

    return response.json()

if __name__ == "__main__":
    jobs = fetch_jobs(sys.argv[1])
    print(f"Fetched {len(jobs)}, inserted {save_jobs('lever', jobs)} new")