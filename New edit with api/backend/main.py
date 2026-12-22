
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import init_db
from .routers import auth, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="ARA Project API",
    description="Backend for ARA Desktop Application",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(auth.router)
app.include_router(users.router)


@app.get("/")
def home():
    return {
        "message": "ARA API is running!"
    }
