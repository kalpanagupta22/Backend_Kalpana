import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


CURRENT_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

PROJECT_ROOT = os.path.dirname(
    CURRENT_DIR
)

SHARED_DB_DIR = os.path.join(
    PROJECT_ROOT,
    "shared_database"
)

os.makedirs(
    SHARED_DB_DIR,
    exist_ok=True
)

DATABASE_PATH = os.path.join(
    SHARED_DB_DIR,
    "shared_users.db"
)

DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False
    }
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()