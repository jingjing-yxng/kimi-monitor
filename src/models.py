"""Pydantic models for Kimi Monitor."""

from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class NewsItem(BaseModel):
    """A news item found by search."""
    id: str
    title: str
    url: str
    source: str
    summary: str
    category: str
    query: str
    hash: str
    importance_score: int = 0
    importance_reason: str = ""
    found_at: datetime = Field(default_factory=datetime.utcnow)


class CampaignStrategy(BaseModel):
    """Marketing strategy for a specific platform."""
    platform: str
    angle: str
    key_message: str
    hook: str
    content: Dict = Field(default_factory=dict)


class Alert(BaseModel):
    """A PR alert with campaigns."""
    id: int | None = None
    news_item: NewsItem
    importance_score: int
    importance_reason: str
    campaigns: Dict[str, CampaignStrategy]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    processed: bool = False


class AlertSummary(BaseModel):
    """Summary of an alert for list views."""
    id: int
    title: str
    source: str
    importance_score: int
    importance_reason: str
    created_at: datetime
    processed: bool


class MonitorStats(BaseModel):
    """Monitor statistics."""
    total_alerts: int
    unprocessed_alerts: int
    last_run: Optional[datetime] = None
    uptime_minutes: int = 0
