from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import places

app = FastAPI()
app.include_router(places.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/about")
def about():
    return {"name": "trip-mate", "description": "경주 여행 도우미"}


@app.get("/api/health")
def health():
    return {"status": "ok"}
