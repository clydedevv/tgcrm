from sqlmodel import create_engine, Session, SQLModel
from app.config import settings

# Handle SQLite specific check for concurrent writes if needed, 
# but standard create_engine is usually fine for low volume.
# For Postgres, DATABASE_URL will be postgresql://...
connect_args = {}
if "sqlite" in settings.DATABASE_URL:
    connect_args = {"check_same_thread": False}

engine = create_engine(settings.DATABASE_URL, echo=False, connect_args=connect_args)

def get_session():
    with Session(engine) as session:
        yield session

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

