from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from src.api.routes.auth import router as auth_router
from src.api.routes.email import router as email_router
from src.api.routes.inbox import router as inbox_router
from src.api.routes.review import router as review_router
from src.api.routes.metrics import router as metrics_router
from src.api.routes.webhooks import router as webhooks_router
from src.core.config import settings
from src.db.database import init_db
from src.services.task_scheduler import shutdown_scheduler, start_scheduler

app = FastAPI(
    title="Customer Support Email Agent",
    description="LangGraph-powered agent that classifies and drafts responses to support emails.",
    version="0.1.0",
    debug=settings.app_debug,
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(email_router, prefix="/api/v1")
app.include_router(inbox_router, prefix="/api/v1")
app.include_router(review_router, prefix="/api/v1")
app.include_router(metrics_router, prefix="/api/v1")
app.include_router(webhooks_router, prefix="/api/v1")


@app.on_event("startup")
async def startup():
    """Initialize database and scheduler on startup."""
    await init_db()
    start_scheduler()


@app.on_event("shutdown")
async def shutdown():
    """Gracefully shut down the scheduler."""
    shutdown_scheduler()


@app.get("/health")
async def health_check() -> dict:
    return {"status": "ok"}


# Mount static files (HTML, CSS, JS)
static_dir = Path(__file__).parent.parent.parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")
