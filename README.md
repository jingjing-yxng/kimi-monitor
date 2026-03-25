# 🚀 The Daily Rundown

AI-powered PR intelligence system that monitors social media and news for Kimi-related and AI industry developments, evaluates importance for PR campaigns, and generates comprehensive marketing strategies.

## Features

- 🔍 **Automated Monitoring**: Checks news every 15 minutes for Kimi and AI industry updates
- 🎯 **Intelligent Scoring**: Evaluates news importance (60+ triggers alert)
- 📢 **Campaign Generation**: Creates strategies for LinkedIn, X, KOL, Press, Instagram, and TikTok
- 🌐 **Web Dashboard**: View alerts and campaigns from anywhere
- 🔔 **Real-time Updates**: Auto-refreshing dashboard with new alerts
- 📋 **One-click Copy**: Copy campaign content to clipboard

## Screenshots

### Dashboard - Alerts View
Monitor important news with importance scores and campaign status.

![Dashboard](docs/images/dashboard.png)

### Alert Detail - Campaign Strategies
View complete marketing campaigns for all 6 platforms with one-click copy.

![Alert Detail](docs/images/alert-detail.png)

### Statistics & Monitoring
Track monitor performance, uptime, and view recent activity logs.

![Statistics](docs/images/stats.png)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Railway / VPS (Docker Container)                           │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  FastAPI + APScheduler (15 min intervals)           │   │
│  │  SQLite (persistent volume)                         │   │
│  │  kimi-cli (for SearchWeb & AI generation)           │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ https://your-app.railway.app
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  Web Dashboard                                              │
│  • Real-time alerts list                                    │
│  • Campaign viewer with copy-to-clipboard                   │
│  • Statistics and monitoring                                │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

### Local Development

```bash
# Clone and navigate
cd the-daily-rundown

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run locally
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Visit `http://localhost:8000` to see the dashboard.

### Docker (Local)

```bash
# Build and run with docker-compose
docker-compose up --build

# Or manually
docker build -t the-daily-rundown .
docker run -p 8000:8000 -v $(pwd)/data:/app/data the-daily-rundown
```

### Deploy to Railway (Recommended)

1. **Create Railway account**: [railway.app](https://railway.app)

2. **Install Railway CLI**:
   ```bash
   npm install -g @railway/cli
   ```

3. **Login and create project**:
   ```bash
   railway login
   railway init
   ```

4. **Add environment variables** in Railway dashboard:
   - `SECRET_KEY` - Generate a secure random string
   - `KIMI_TOKEN` - Your kimi-cli authentication (if needed)

5. **Deploy**:
   ```bash
   railway up
   ```

6. **Add persistent volume**:
   - Go to Railway dashboard
   - Add Volume → Mount path: `/app/data`

7. **Generate domain**:
   - Settings → Generate Domain

## Configuration

Edit `.env` file:

```env
# API
SECRET_KEY=your-secret-key-here

# Monitor
MONITOR_INTERVAL_MINUTES=15
IMPORTANCE_THRESHOLD=60
MAX_ALERTS_PER_RUN=3

# Optional: Webhooks for notifications
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
```

## Importance Scoring

| Signal | Score | Triggers Alert |
|--------|-------|----------------|
| Cursor "powered by Claude" | 100 | ✅ Yes |
| Direct Kimi mention | 85 | ✅ Yes |
| Cursor competitor news | 75 | ✅ Yes |
| Claude Code news | 70 | ✅ Yes |
| AI coding benchmark | 55 | ❌ No |

Threshold: **60+** triggers full campaign generation

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Dashboard UI |
| `/api/health` | GET | Health check |
| `/api/stats` | GET | Monitor statistics |
| `/api/alerts` | GET | List all alerts |
| `/api/alerts/:id` | GET | Get single alert |
| `/api/alerts/:id/process` | POST | Mark as processed |
| `/api/trigger` | POST | Manual trigger |

## Campaign Outputs

For each high-importance alert, generates:

### LinkedIn
- Professional thought leadership posts
- Engagement hooks and CTAs
- Optimal posting times

### X/Twitter  
- Viral 5-tweet thread structures
- Engagement tactics
- Best hashtags

### KOL/Influencer
- Target tier breakdown (Nano/Micro/Mid)
- Content concepts
- Outreach DM templates

### Press
- Press release headlines
- Spokesperson quotes
- Target media outlets

### Instagram
- Reel concepts and scripts
- Visual aesthetic guidelines
- Hashtag sets

### TikTok
- Video scripts with hooks
- Trending sound recommendations
- Posting schedule

## Project Structure

```
the-daily-rundown/
├── src/
│   ├── main.py           # FastAPI app + scheduler
│   ├── config.py         # Configuration
│   ├── models.py         # Pydantic models
│   ├── database.py       # SQLite operations
│   ├── monitor.py        # News collection logic
│   └── campaigns.py      # Campaign generation
├── static/               # Frontend assets
│   ├── index.html        # Dashboard
│   ├── css/style.css     # Styles
│   └── js/app.js         # Frontend logic
├── data/                 # Persistent data
├── Dockerfile            # Container definition
├── docker-compose.yml    # Local Docker setup
├── railway.json          # Railway config
├── requirements.txt      # Python deps
└── README.md            # This file
```

## Monitoring

The monitor runs automatically every 15 minutes via APScheduler. You can also:

1. **Trigger manually**: Click "Run Monitor Now" in dashboard
2. **Check status**: View `/api/health` endpoint
3. **View logs**: Check Railway logs or local `data/monitor.log`

## Troubleshooting

### kimi-cli not found
Make sure kimi-cli is installed and in PATH. In Docker, it's installed automatically.

### No alerts appearing
- Check monitor is running: `/api/health`
- Check logs for errors
- Verify SearchWeb is working (requires kimi context)

### Database issues
- SQLite database persists in `/app/data/alerts.db`
- On Railway, ensure Volume is mounted at `/app/data`

## Development

```bash
# Run tests
pytest

# Format code
black src/
isort src/

# Type checking
mypy src/
```

## License

MIT

## Support

For issues or questions, please open a GitHub issue.
