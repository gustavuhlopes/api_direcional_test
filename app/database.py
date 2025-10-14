from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os


load_dotenv()


DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    pg_user = os.getenv("POSTGRES_USER", os.getenv("POSTGRESUSER", "user"))
    pg_password = os.getenv("POSTGRES_PASSWORD", os.getenv("POSTGRESPASSWORD", "password"))
    pg_db = os.getenv("POSTGRES_DB", os.getenv("POSTGRESDB", "db"))
    pg_host = os.getenv("DB_HOST", os.getenv("PGHOST", "db"))
    pg_port = os.getenv("DB_PORT", os.getenv("PGPORT", "5432"))
    DATABASE_URL = f"postgresql://{pg_user}:{pg_password}@{pg_host}:{pg_port}/{pg_db}"



engine = create_engine(DATABASE_URL)


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
