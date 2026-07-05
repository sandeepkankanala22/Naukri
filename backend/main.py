"""FastAPI application entry point."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.config import FRONTEND_DIR, HOST, PORT
from backend.routes.analyze import router as analyze_router
from backend.routes.export import router as export_router
from backend.routes.insights import router as insights_router
from database import init_db

app = FastAPI(
    title="Skill Trend Analyzer",
    description="Market intelligence tool for job seekers — analyze skill trends from Naukri job postings.",
    version="0.4.0",
)

app.include_router(analyze_router)
app.include_router(insights_router)
app.include_router(export_router)

static_dir = FRONTEND_DIR / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "Skill Trend Analyzer", "port": PORT}


@app.get("/")
def serve_index():
    index_path = FRONTEND_DIR / "index.html"
    return FileResponse(index_path)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host=HOST, port=PORT, reload=True)
