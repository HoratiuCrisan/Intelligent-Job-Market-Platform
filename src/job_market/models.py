from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from job_market.db import engine

class Base(DeclarativeBase):
    pass

class RawJob(Base):
    __tablename__ = "raw_jobs"
    __table_args__ = (UniqueConstraint("source", "external_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str]
    external_id: Mapped[str]
    payload: Mapped[dict] = mapped_column(JSONB)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    raw_job_id: Mapped[int] = mapped_column(ForeignKey("raw_jobs.id"), unique=True)
    title: Mapped[str]
    company: Mapped[str]
    location: Mapped[str | None]
    description: Mapped[str]
    url: Mapped[str]
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

class JobSkill(Base):
    __tablename__ = "job_skills"

    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"), primary_key=True)
    skill: Mapped[str] = mapped_column(primary_key=True)

class CleanSkill(Base):
    __tablename__ = "job_skills_clean"

    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"), primary_key=True)
    skill: Mapped[str] = mapped_column(primary_key=True)

if __name__ == "__main__":
    Base.metadata.create_all(engine)
    print("Raw jobs table created")