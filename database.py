from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# SQLite database (no setup needed - perfect for learning)
DATABASE_URL: str = "sqlite:///./test.db"

engine = create_engine(DATABASE_URL,
                       connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dependency - used in every route to get a DB session


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
