import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Loyiha ildizidagi .env faylini yuklash
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR / ".env")

DATA_DIR = ROOT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DEFAULT_DB_PATH = (DATA_DIR / "football.db").as_posix()

DATABASE_URL = os.getenv("DATABASE_URL")

ENVIRONMENT = (os.getenv("ENVIRONMENT") or "development").strip().lower()
IS_PRODUCTION_ENV = (
    ENVIRONMENT == "production"
    or os.getenv("RAILWAY_ENVIRONMENT") is not None
    or os.getenv("RAILWAY_PROJECT_ID") is not None
    or os.getenv("RENDER") is not None
)


def validate_database_url(database_url: str | None, is_production: bool = False) -> str:
    raw = (database_url or "").strip()
    if not raw:
        if is_production:
            raise RuntimeError("DATABASE_URL is required in production.")
        return f"sqlite:///{DEFAULT_DB_PATH}"
    if is_production and raw.lower().startswith("sqlite"):
        raise RuntimeError("SQLite is not permitted in production.")
    if raw in ("sqlite:///./football.db", "sqlite:///football.db"):
        return f"sqlite:///{DEFAULT_DB_PATH}"
    if raw.startswith("sqlite:///./data/"):
        rel_path = raw.replace("sqlite:///./", "")
        return f"sqlite:///{(ROOT_DIR / rel_path).as_posix()}"
    if raw.startswith("postgres://"):
        return raw.replace("postgres://", "postgresql+psycopg2://", 1)
    if raw.startswith("postgresql://") and not raw.startswith("postgresql+"):
        return raw.replace("postgresql://", "postgresql+psycopg2://", 1)
    return raw


# Agar DATABASE_URL ko'rsatilmagan bo'lsa yoki eski ./football.db ko'rinishida bo'lsa, data/football.db ga yo'naltiramiz
DATABASE_URL = validate_database_url(DATABASE_URL, IS_PRODUCTION_ENV)

# SQLite uchun maxsus parametr, PostgreSQL uchun shart emas
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args=connect_args,
        pool_pre_ping=True,
    )
    from sqlalchemy import event

    @event.listens_for(engine, "connect")
    def _configure_sqlite(conn, _connection_record):
        conn.execute("PRAGMA busy_timeout=10000")
        conn.execute("PRAGMA foreign_keys=ON")
else:
    engine = create_engine(
        DATABASE_URL,
        connect_args=connect_args,
        pool_pre_ping=True,
        pool_size=int(os.getenv("DB_POOL_SIZE", "5")),
        max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "10")),
        pool_recycle=int(os.getenv("DB_POOL_RECYCLE_SECONDS", "1800")),
    )


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

