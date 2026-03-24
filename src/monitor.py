"""Monitor logic for news collection and evaluation."""

import hashlib
from datetime import datetime
from typing import List, Tuple, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

from .config import settings
from .models import NewsItem, Alert
from .campaigns import CampaignGenerator
from .database import db


# Search configuration
SEARCH_TASKS = [
    # Kimi direct news
    ("Kimi AI news today", "kimi_direct"),
    ("Kimi k1.5 model", "kimi_direct"),
    ("Moonshot AI news", "kimi_direct"),
    
    # Cursor/competitor news
    ("Cursor AI news", "competitor_cursor"),
    ("Cursor powered by Claude", "competitor_cursor"),
    
    # Other competitors
    ("Claude Code news", "competitor_claude"),
    ("GitHub Copilot news", "competitor_copilot"),
    
    # AI coding industry
    ("AI coding assistant news", "ai_coding"),
    ("AI IDE news 2024", "ai_coding"),
    ("coding AI benchmark", "ai_coding"),
    
    # General AI industry
    ("OpenAI news today", "ai_industry"),
    ("AI agent news", "ai_industry"),
]


def get_hash(title: str, url: str) -> str:
    """Generate unique hash for news item."""
    return hashlib.md5(f"{title}{url}".encode()).hexdigest()[:16]


def search_news(query: str, category: str) -> List[NewsItem]:
    """Search for news using SearchWeb."""
    results = []
    
    try:
        # Import SearchWeb from kimi-cli
        try:
            from kimi_cli.tools import SearchWeb
        except ImportError:
            print(f"SearchWeb not available - kimi-cli context required")
            return []
        
        search_results = SearchWeb.search(query=query, limit=5, include_content=True)
        
        for r in search_results:
            if hasattr(r, 'title'):
                item = NewsItem(
                    id="",
                    title=r.title,
                    url=r.url,
                    source=r.url.split('/')[2] if r.url else "unknown",
                    summary=getattr(r, 'snippet', '')[:500],
                    category=category,
                    query=query,
                    hash=get_hash(r.title, r.url)
                )
            else:
                item = NewsItem(
                    id="",
                    title=r.get('title', ''),
                    url=r.get('url', ''),
                    source=r.get('url', '').split('/')[2] if r.get('url') else "unknown",
                    summary=r.get('snippet', '')[:500],
                    category=category,
                    query=query,
                    hash=get_hash(r.get('title', ''), r.get('url', ''))
                )
            results.append(item)
        
        time.sleep(0.3)  # Rate limiting
        
    except Exception as e:
        print(f"Search error for '{query[:30]}...': {e}")
    
    return results


def evaluate_importance(item: NewsItem) -> Tuple[bool, int, str]:
    """Evaluate if news warrants PR campaign."""
    text = f"{item.title} {item.summary}".lower()
    score = 0
    reasons = []
    
    # Critical signals
    if "cursor powered by" in text or "cursor + claude" in text:
        score += 100
        reasons.append("Cursor 'powered by Claude' - Counter-campaign needed")
    elif "cursor" in text and "claude" in text:
        score += 90
        reasons.append("Cursor+Claude partnership detected")
    
    # High signals
    if "kimi" in text or "moonshot ai" in text:
        score += 85
        reasons.append("Direct Kimi/Moonshot mention")
    if "cursor" in text:
        score += 75
        reasons.append("Cursor competitor news")
    if "claude code" in text:
        score += 70
        reasons.append("Claude Code news")
    if "copilot" in text:
        score += 65
        reasons.append("GitHub Copilot news")
    
    # Medium signals
    if any(x in text for x in ["coding benchmark", "ai coding", "ai programming"]):
        score += 55
        reasons.append("AI coding industry news")
    if "ai agent" in text:
        score += 50
        reasons.append("AI agent trend")
    
    # Boost for direct category
    if item.category == "kimi_direct":
        score += 10
    
    is_important = score >= settings.importance_threshold
    reason_text = "; ".join(reasons[:2]) if reasons else "AI industry relevance"
    
    return is_important, min(score, 100), reason_text


def run_monitor_cycle() -> Dict:
    """Run a complete monitor cycle."""
    print("="*60)
    print("🚀 KIMI MONITOR CYCLE STARTING")
    print("="*60)
    
    # Phase 1: Collect news in parallel
    print("\n📡 PHASE 1: Parallel News Collection")
    all_results = []
    
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {
            executor.submit(search_news, query, category): (query, category)
            for query, category in SEARCH_TASKS
        }
        
        for future in as_completed(futures):
            query, category = futures[future]
            try:
                results = future.result(timeout=60)
                all_results.extend(results)
                if results:
                    print(f"  ✅ '{query[:35]}...' → {len(results)} items")
            except Exception as e:
                print(f"  ❌ '{query[:35]}...' failed: {e}")
    
    print(f"\nTotal collected: {len(all_results)} items")
    
    # Phase 2: Deduplicate
    unique = []
    for item in all_results:
        if not db.is_hash_processed(item.hash):
            unique.append(item)
            db.add_processed_hash(item.hash)
    
    print(f"Unique after dedup: {len(unique)}")
    
    # Phase 3: Evaluate importance
    print("\n🎯 PHASE 2: Evaluating Importance")
    important = []
    for item in unique:
        is_imp, score, reason = evaluate_importance(item)
        if is_imp:
            item.importance_score = score
            item.importance_reason = reason
            important.append(item)
            print(f"🚨 ({score}) {item.title[:50]}...")
    
    # Phase 4: Generate campaigns
    alerts_created = 0
    if important:
        print(f"\n🎨 PHASE 3: Generating Campaign Strategies")
        
        for item in important[:settings.max_alerts_per_run]:
            print(f"\nProcessing: {item.title[:40]}...")
            
            # Generate campaigns
            generator = CampaignGenerator(item)
            campaigns = generator.generate_all()
            
            # Create alert
            alert = Alert(
                news_item=item,
                importance_score=item.importance_score,
                importance_reason=item.importance_reason,
                campaigns=campaigns
            )
            
            alert_id = db.create_alert(alert)
            alerts_created += 1
            print(f"  ✅ Alert #{alert_id} created")
    
    # Update stats
    db.update_last_run()
    
    print("="*60)
    print(f"✅ CYCLE COMPLETE - Alerts created: {alerts_created}")
    print("="*60)
    
    return {
        "items_collected": len(all_results),
        "unique_items": len(unique),
        "important_items": len(important),
        "alerts_created": alerts_created
    }
