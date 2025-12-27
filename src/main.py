from contextlib import asynccontextmanager
from fastapi import FastAPI
from config.database import db
from routers import leads

@asynccontextmanager
async def lifespan(app: FastAPI):
    db.connect()
    yield
    db.close()

app = FastAPI(lifespan=lifespan)

app.include_router(leads.router)
