from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "fixly.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)


@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def init_db():
    from . import models  # noqa: F401
    from .security import hash_password

    Base.metadata.create_all(bind=engine)

    # Seed default admin operator if none exists
    db = SessionLocal()
    try:
        if db.query(models.Operator).count() == 0:
            admin = models.Operator(
                username="admin",
                password_hash=hash_password("admin123"),
                full_name="Agency Administrator",
                role="admin",
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()
