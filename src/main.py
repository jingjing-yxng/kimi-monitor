"""Main FastAPI application for Kimi Monitor."""

import os
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from .config import settings, STATIC_DIR
from .database import db
from .monitor import run_monitor_cycle
from .models import AlertSummary, MonitorStats

# Global scheduler
scheduler = BackgroundScheduler()


def scheduled_monitor_job():
    """Job to run monitor on schedule."""
    try:
        print(f"[{datetime.utcnow().isoformat()}] Running scheduled monitor job...")
        run_monitor_cycle()
    except Exception as e:
        print(f"Scheduled job error: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("="*60)
    print("🚀 KIMI MONITOR STARTING")
    print("="*60)
    
    # Start scheduler
    scheduler.add_job(
        scheduled_monitor_job,
        trigger=IntervalTrigger(minutes=settings.monitor_interval_minutes),
        id="monitor_job",
        name="Kimi Monitor News Collection",
        replace_existing=True
    )
    scheduler.start()
    print(f"✅ Scheduler started ({settings.monitor_interval_minutes} min intervals)")
    
    yield
    
    # Shutdown
    print("\n🛑 Shutting down...")
    scheduler.shutdown()
    print("✅ Scheduler stopped")


# Create FastAPI app
app = FastAPI(
    title="Kimi Monitor",
    description="AI-powered PR intelligence system for Kimi",
    version="1.0.0",
    lifespan=lifespan
)

# Static files and templates
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=STATIC_DIR)


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "scheduler_running": scheduler.running,
        "version": "1.0.0"
    }


@app.get("/api/stats")
async def get_stats():
    """Get monitor statistics."""
    stats = db.get_stats()
    return {
        "total_alerts": stats["total_alerts"],
        "unprocessed_alerts": stats["unprocessed_alerts"],
        "last_run": stats["last_run"].isoformat() if stats["last_run"] else None,
        "started_at": stats["started_at"].isoformat(),
        "monitor_interval_minutes": settings.monitor_interval_minutes
    }


@app.get("/api/alerts")
async def get_alerts(limit: int = 100, processed: bool | None = None):
    """Get list of alerts."""
    alerts = db.get_alerts(limit=limit, processed=processed)
    return {
        "alerts": [alert.model_dump() for alert in alerts],
        "count": len(alerts)
    }


@app.get("/api/alerts/{alert_id}")
async def get_alert(alert_id: int):
    """Get a single alert by ID."""
    alert = db.get_alert(alert_id)
    if not alert:
        return JSONResponse(
            status_code=404,
            content={"error": "Alert not found"}
        )
    
    # Convert campaigns to dict for JSON serialization
    campaigns_dict = {}
    for platform, strategy in alert.campaigns.items():
        if hasattr(strategy, 'model_dump'):
            campaigns_dict[platform] = strategy.model_dump()
        else:
            campaigns_dict[platform] = strategy
    
    return {
        "id": alert.id,
        "news_item": alert.news_item.model_dump(),
        "importance_score": alert.importance_score,
        "importance_reason": alert.importance_reason,
        "campaigns": campaigns_dict,
        "created_at": alert.created_at.isoformat(),
        "processed": alert.processed
    }


@app.post("/api/alerts/{alert_id}/process")
async def mark_alert_processed(alert_id: int):
    """Mark an alert as processed."""
    db.mark_alert_processed(alert_id)
    return {"success": True, "message": f"Alert {alert_id} marked as processed"}


@app.post("/api/trigger")
async def trigger_monitor():
    """Manually trigger a monitor run."""
    try:
        result = run_monitor_cycle()
        return {
            "success": True,
            "message": "Monitor cycle completed",
            "result": result
        }
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )
