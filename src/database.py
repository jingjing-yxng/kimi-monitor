"""Database operations for Kimi Monitor."""

import json
import hashlib
from datetime import datetime
from typing import List, Optional
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from .config import settings
from .models import NewsItem, Alert, AlertSummary

Base = declarative_base()


class AlertModel(Base):
    """SQLAlchemy model for alerts."""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    hash = Column(String(32), unique=True, index=True)
    title = Column(Text)
    url = Column(Text)
    source = Column(String(255))
    summary = Column(Text)
    category = Column(String(100))
    query = Column(String(500))
    importance_score = Column(Integer)
    importance_reason = Column(Text)
    news_item_json = Column(Text)  # JSON serialized NewsItem
    campaigns_json = Column(Text)  # JSON serialized campaigns
    created_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)


class ProcessedHashModel(Base):
    """Track processed news hashes for deduplication."""
    __tablename__ = "processed_hashes"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    hash = Column(String(32), unique=True, index=True)
    processed_at = Column(DateTime, default=datetime.utcnow)


class MonitorStateModel(Base):
    """Monitor state tracking."""
    __tablename__ = "monitor_state"
    
    id = Column(Integer, primary_key=True)
    last_run = Column(DateTime, nullable=True)
    total_alerts = Column(Integer, default=0)
    started_at = Column(DateTime, default=datetime.utcnow)


# Database engine and session
engine = create_engine(f"sqlite:///{settings.database_path}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class Database:
    """Database operations."""
    
    def __init__(self):
        self.Session = SessionLocal
        init_db()
    
    def is_hash_processed(self, hash_val: str) -> bool:
        """Check if a news hash has been processed."""
        with self.Session() as db:
            return db.query(ProcessedHashModel).filter_by(hash=hash_val).first() is not None
    
    def add_processed_hash(self, hash_val: str):
        """Add a hash to processed list."""
        with self.Session() as db:
            # Keep only last 1000 hashes
            count = db.query(ProcessedHashModel).count()
            if count >= 1000:
                oldest = db.query(ProcessedHashModel).order_by(ProcessedHashModel.processed_at).first()
                if oldest:
                    db.delete(oldest)
            
            db.add(ProcessedHashModel(hash=hash_val))
            db.commit()
    
    def create_alert(self, alert: Alert) -> int:
        """Create a new alert and return its ID."""
        with self.Session() as db:
            db_alert = AlertModel(
                hash=alert.news_item.hash,
                title=alert.news_item.title,
                url=alert.news_item.url,
                source=alert.news_item.source,
                summary=alert.news_item.summary,
                category=alert.news_item.category,
                query=alert.news_item.query,
                importance_score=alert.importance_score,
                importance_reason=alert.importance_reason,
                news_item_json=alert.news_item.model_dump_json(),
                campaigns_json=json.dumps({
                    k: v.model_dump() if hasattr(v, 'model_dump') else v
                    for k, v in alert.campaigns.items()
                }),
                created_at=alert.created_at,
                processed=alert.processed
            )
            db.add(db_alert)
            db.commit()
            db.refresh(db_alert)
            
            # Update total alerts count
            state = db.query(MonitorStateModel).first()
            if state:
                state.total_alerts += 1
                db.commit()
            
            return db_alert.id
    
    def get_alerts(self, limit: int = 100, processed: bool | None = None) -> List[AlertSummary]:
        """Get alerts with optional filtering."""
        with self.Session() as db:
            query = db.query(AlertModel).order_by(AlertModel.created_at.desc())
            
            if processed is not None:
                query = query.filter(AlertModel.processed == processed)
            
            alerts = query.limit(limit).all()
            
            return [
                AlertSummary(
                    id=a.id,
                    title=a.title,
                    source=a.source,
                    importance_score=a.importance_score,
                    importance_reason=a.importance_reason,
                    created_at=a.created_at,
                    processed=a.processed
                )
                for a in alerts
            ]
    
    def get_alert(self, alert_id: int) -> Optional[Alert]:
        """Get a single alert by ID."""
        with self.Session() as db:
            a = db.query(AlertModel).filter_by(id=alert_id).first()
            if not a:
                return None
            
            news_item = NewsItem.model_validate_json(a.news_item_json)
            campaigns = json.loads(a.campaigns_json)
            
            return Alert(
                id=a.id,
                news_item=news_item,
                importance_score=a.importance_score,
                importance_reason=a.importance_reason,
                campaigns=campaigns,
                created_at=a.created_at,
                processed=a.processed
            )
    
    def mark_alert_processed(self, alert_id: int):
        """Mark an alert as processed."""
        with self.Session() as db:
            alert = db.query(AlertModel).filter_by(id=alert_id).first()
            if alert:
                alert.processed = True
                db.commit()
    
    def get_stats(self) -> dict:
        """Get monitor statistics."""
        with self.Session() as db:
            total = db.query(AlertModel).count()
            unprocessed = db.query(AlertModel).filter_by(processed=False).count()
            state = db.query(MonitorStateModel).first()
            
            return {
                "total_alerts": total,
                "unprocessed_alerts": unprocessed,
                "last_run": state.last_run if state else None,
                "started_at": state.started_at if state else datetime.utcnow()
            }
    
    def update_last_run(self):
        """Update the last run timestamp."""
        with self.Session() as db:
            state = db.query(MonitorStateModel).first()
            if not state:
                state = MonitorStateModel()
                db.add(state)
            state.last_run = datetime.utcnow()
            db.commit()


# Global database instance
db = Database()
