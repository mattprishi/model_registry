from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# В реальном проде здесь был бы URL к PostgreSQL, ноооо
SQLALCHEMY_DATABASE_URL = "sqlite:///./registry.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
