# Instagram Scraper API

Simple web app to scrape Instagram data using Apify. Built with FastAPI + SQLite.

**What it does:** Scrapes posts, profiles, hashtags, and comments. Has a simple web UI and exports to JSON.

## Quick Start

You'll need Python 3.8+ and an [Apify API key](https://apify.com/).

```bash
# Setup
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Add your Apify key to .env
cp .env.example .env
# Edit .env -> APIFY_API_KEY=your_key_here

# Run
python -m uvicorn app.main:app --reload
```

Open http://localhost:8000 for the web UI, or http://localhost:8000/docs for API docs.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `APIFY_API_KEY` | (required) | Your Apify API key |
| `APIFY_ACTOR_ID` | `apify/instagram-scraper` | Apify actor to use |
| `DATABASE_URL` | `sqlite:///./jobs.db` | Database connection string |
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `8000` | Server port |
| `DEBUG` | `false` | Enable debug mode |

## Scrape Types

- **post** - Scrape a single Instagram post
- **profile** - Scrape posts from a user profile  
- **hashtag** - Scrape posts from a hashtag page
- **comments** - Scrape comments from a post

## API Usage

**Start a scrape job:**
```bash
curl -X POST http://localhost:8000/api/scrape \
  -H "Content-Type: application/json" \
  -d '{"type": "post", "url": "https://www.instagram.com/p/ABC123/", "results_limit": 100}'
```

| Field | Type | Description |
|-------|------|-------------|
| `type` | string | One of: `post`, `profile`, `hashtag`, `comments` |
| `url` | string | Instagram URL to scrape |
| `keyword` | string | (optional) Filter results by keyword |
| `results_limit` | int | Max results (1-100, default: 100) |

**Other endpoints:**
- `GET /api/jobs/{job_id}` - Check job status
- `GET /api/jobs/{job_id}/download` - Download results as JSON
- `GET /api/jobs` - List all jobs
- `DELETE /api/jobs/{job_id}` - Delete a job
- `GET /health` - Health check

## Common Issues

- **"Database is locked"** - SQLite concurrency issue. Use PostgreSQL for production.
- **Apify job fails** - Check your API key and credits. Make sure the Instagram URL is public.
- **Job stuck on "running"** - Hit the Refresh button to sync with Apify.

## Production

For production, switch to PostgreSQL, add auth, and use gunicorn:

```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## License

MIT
