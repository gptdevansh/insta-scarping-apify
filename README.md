# Instagram Scraper API

Simple web app to scrape Instagram data using Apify. Built with FastAPI + SQLite.

**What it does:** Scrapes posts, profiles, hashtags, and comments. Has a simple web UI and exports to JSON/CSV.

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

## API Usage

**Start a scrape job:**
```bash
curl -X POST http://localhost:8000/api/scrape \
  -H "Content-Type: application/json" \
  -d '{"type": "post", "url": "https://www.instagram.com/p/ABC123/", "results_limit": 100}'
```

**Check job status:** `GET /api/jobs/{job_id}`

**Download results:** `GET /api/jobs/{job_id}/download?format=json` (or `csv`)

**List all jobs:** `GET /api/jobs`

**Delete a job:** `DELETE /api/jobs/{job_id}`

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
