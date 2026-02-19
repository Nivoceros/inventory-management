from contextlib import asynccontextmanager

from fastapi import FastAPI

import models  # noqa: F401
from database import Base, engine


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Inventory Management System", lifespan=lifespan)


@app.get("/health")
def health_check():
    return {"status": "ok"}
