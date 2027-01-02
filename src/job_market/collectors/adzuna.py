import os
import sys
import httpx

from dotenv import load_dotenv

from job_market.collectors.storage import save_jobs
from job_market.config import settings

load_dotenv()

API_URL=os.environ["ADZUNA_JOBS_API"]

def fetch_jobs(country: str, pages: int = 3) -> list[dict]:
    params = {
        "app_id": settings.adzuna_app_id,
        "app_key": settings.adzuna_app_key.get_secret_value(),
        "results_per_page": 50,
        "category": "it-jobs",
    }
    jobs = []

    for page in range(1, pages + 1):
        url = API_URL.format(country=country, page=page)
        response = httpx.get(url, params=params, timeout=30)
        response.raise_for_status()
        jobs.extend(response.json()["results"])

    return jobs

if __name__ == "__main__": 
    jobs = fetch_jobs(sys.argv[1])
    print(f"Fetched {len(jobs)}, inserted {save_jobs('adzuna', jobs)} new")