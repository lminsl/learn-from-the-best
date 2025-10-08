# Quick Start Guide - Learn From The Best

Get up and running in 5 minutes!

## Prerequisites

Make sure these are installed and running:
- ✅ PostgreSQL 15+ with pgvector
- ✅ Ollama with Llama 3
- ✅ Python 3.11+
- ✅ Node.js 18+

## First Time Setup (One Time Only)

```bash
# 1. Install Python dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Install frontend dependencies
cd frontend
npm install
cd ..

# 3. Set up environment
cp .env.example .env
# Edit .env if needed (default settings work for most cases)

# 4. Initialize database and load all data
python backend/init_db.py
python backend/scripts/marcus_aurelius/download_meditations.py
python backend/scripts/marcus_aurelius/parse_meditations.py
python backend/scripts/marcus_aurelius/load_to_database.py
python backend/scripts/sam_altman/scrape_blog.py
python backend/scripts/sam_altman/parse_blog.py
python backend/scripts/sam_altman/load_to_database.py
python backend/scripts/paul_graham/scrape_essays.py
python backend/scripts/paul_graham/parse_essays.py
python backend/scripts/paul_graham/load_to_database.py
```

**This will take ~5-10 minutes** (mostly downloading and embedding generation).

## Every Time You Want to Run

**Terminal 1 - Backend**:
```bash
./start_backend.sh
```

**Terminal 2 - Frontend**:
```bash
./start_frontend.sh
```

**Browser**:
```
http://localhost:3000
```

That's it!

## What to Try

### Ask Marcus Aurelius:
- "How should I deal with difficult people?"
- "What is the nature of happiness?"
- "How can I find inner peace?"
- "What should I focus on in life?"

### Ask Sam Altman:
- "What makes a startup successful?"
- "How should I think about fundraising?"
- "What advice do you have for ambitious 19 year olds?"
- "How do I build a great team?"

### Ask Paul Graham:
- "How do I get good startup ideas?"
- "What does it mean to do things that don't scale?"
- "How can I become a better writer?"
- "What should I work on?"

## Verify Everything Works

```bash
# Check database and all figures
source venv/bin/activate
python backend/verify_production_ready.py

# Test all 3 figures
python backend/test_all_figures.py
```

Both should show all green checkmarks!

## Troubleshooting

### "Database connection failed"
```bash
# Start PostgreSQL
brew services start postgresql@15
```

### "Ollama not accessible"
```bash
# Start Ollama
brew services start ollama
```

### "Failed to load figures" in UI
```bash
# Make sure backend is running on port 8000
curl http://localhost:8000/api/figures
```

### Slow first response
- This is normal! First query loads the model (~15-20 seconds)
- Subsequent queries are faster (~8-12 seconds)

## Project Structure

- `backend/` - Python FastAPI backend
- `frontend/` - Next.js TypeScript frontend
- `backend/scripts/` - Data collection scripts
- `*.md` files - Comprehensive documentation

## Next Steps

Once you've tried it:
1. Read USAGE.md for detailed usage guide
2. Read DEPLOYMENT.md if you want to deploy
3. Read DEVLOG.md for full development history
4. Read MVP_COMPLETE.md for comprehensive overview

## Support

This is a complete, working MVP with:
- ✅ 3 figures with rich data (1,530 total chunks)
- ✅ RAG pipeline with citations
- ✅ Clean UI
- ✅ Full documentation

Enjoy chatting with the best minds in history! 🚀
