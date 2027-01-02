import html

from datetime import UTC, datetime
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from job_market.db import engine
from job_market.models import Job, RawJob

def to_text(value: str) -> str:
    return BeautifulSoup(value, "html.parser").get_text(" ", strip=True)

def from_greenhouse(p: dict) -> dict:
    return {
        "title": p["title"],
        "company": p["company_name"],
        "location": (p.get("location") or {}).get("name"),
        "description": to_text(html.unescape(p["content"])),
        "url": p["absolute_url"],
        "published_at": p.get("first_published"),
    }

def from_lever(p: dict) -> dict:
    parts = [p.get("descriptionPlain", "")]
    for section in p.get("lists", []):
        parts += [section["text"], to_text(section["content"])]
    parts.append(p.get("additionalPlain", ""))
    created = p.get("createdAt")

    return {
        "title": p["text"],
        "company": urlparse(p["hostedUrl"]).path.split("/")[1],
        "location": p.get("categories", {}).get("location"),
        "description": "\n".join(parts),
        "url": p["hostedUrl"],
        "published_at": datetime.fromtimestamp(created / 1000, UTC) if created else None,
    }

def from_adzuna(p: dict) -> dict:
    return {
        "title": to_text(p["title"]),
        "company": p.get("company", {}).get("display_name", "Unknown"),
        "location": p.get("location", {}).get("display_name"),
        "description": to_text(p["description"]),
        "url": p["redirect_url"],
        "published_at": p.get("created"),
    }

PARSERS = {"greenhouse": from_greenhouse, "lever": from_lever, "adzuna": from_adzuna}

def transform() -> int:
    inserted = 0
    with Session(engine) as session, session.begin():
        for raw in session.scalars(select(RawJob)):
            values = PARSERS[raw.source](raw.payload)
            statement = (
                insert(Job)
                .values(raw_job_id=raw.id, **values)
                .on_conflict_do_nothing()
                .returning(Job.id)
            )

            if session.execute(statement).first():
                inserted += 1

    return inserted

if __name__ == "__main__":
    print(f"Inserted {transform()} jobs")