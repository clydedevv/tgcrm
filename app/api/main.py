from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.db import create_db_and_tables
from app.api.routes import health, export

@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup
    create_db_and_tables()
    yield
    # On shutdown

app = FastAPI(title="TG CRM Bot API", lifespan=lifespan)

app.include_router(health.router)
app.include_router(export.router)

