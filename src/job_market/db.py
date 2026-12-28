import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text
from job_market.config import settings

load_dotenv()

url = URL.create(
    "postgresql+psycopg",
    username=settings.postgres_user,
    password=settings.postgres_password.get_secret_value(),
    host=settings.postgres_host,
    port=settings.postgres_port,
    database=settings.postgres_db,
)

engine = create_engine(url)

if __name__ == "__main__":
    with engine.connect() as conn:
        print(conn.execute(text("SELECT version()")).scalar())