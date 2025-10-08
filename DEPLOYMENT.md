# Deployment Guide

This guide covers deploying the Learn From The Best application to production.

## Architecture

- **Frontend**: Vercel (recommended) or any static hosting
- **Backend**: Railway, Fly.io, or any Python hosting
- **Database**: Railway PostgreSQL, Supabase, or Neon (with pgvector support)

## Environment Variables

### Backend (.env)

```bash
# Database
DATABASE_URL=postgresql://user:password@host:port/dbname
POSTGRES_USER=your_user
POSTGRES_PASSWORD=your_password
POSTGRES_DB=learn_from_the_best
DB_HOST=your_db_host
DB_PORT=5432

# Ollama (if self-hosted)
OLLAMA_BASE_URL=http://your-ollama-instance:11434
OLLAMA_MODEL=llama3

# API
API_HOST=0.0.0.0
API_PORT=8000
API_CORS_ORIGINS=https://your-frontend-domain.com

# Frontend
NEXT_PUBLIC_API_URL=https://your-backend-domain.com
```

### Frontend (.env.local)

```bash
NEXT_PUBLIC_API_URL=https://your-backend-domain.com
```

## Deployment Options

### Option 1: Vercel (Frontend) + Railway (Backend + Database)

**Backend on Railway**:
1. Create new project on Railway
2. Add PostgreSQL service (includes pgvector)
3. Add Python service
4. Set environment variables
5. Deploy from GitHub
6. Note: Ollama needs to run on Railway or external service

**Frontend on Vercel**:
1. Connect GitHub repository
2. Set root directory to `frontend`
3. Set environment variable: `NEXT_PUBLIC_API_URL`
4. Deploy

### Option 2: All-in-One VPS (DigitalOcean, Linode, etc.)

1. Set up VPS with Ubuntu 22.04+
2. Install PostgreSQL 15, pgvector, Ollama
3. Clone repository
4. Set up Python environment
5. Run backend with systemd or PM2
6. Build frontend and serve with nginx
7. Set up SSL with Let's Encrypt

### Option 3: Docker Compose (Future)

Docker configuration to be added for easy deployment.

## Database Setup

1. Create database with pgvector:
```sql
CREATE EXTENSION vector;
```

2. Run schema:
```bash
psql $DATABASE_URL < backend/schema.sql
```

3. Load data:
```bash
python backend/init_db.py
python backend/scripts/marcus_aurelius/load_to_database.py
```

## Ollama Considerations

**Challenge**: Ollama requires GPU for good performance and is resource-intensive.

**Options**:
1. **Self-hosted**: Deploy Ollama on separate GPU instance
2. **OpenAI API**: Replace Ollama with OpenAI API (requires code changes, adds costs)
3. **Groq**: Fast inference API (requires code changes, free tier available)
4. **Together AI**: Llama 3 hosting (requires code changes)

**For MVP**: Recommend using OpenAI API or Groq for deployment to avoid hosting Ollama.

## Production Checklist

- [ ] Set up PostgreSQL with pgvector
- [ ] Run database migrations
- [ ] Load figure data (Marcus Aurelius)
- [ ] Configure environment variables
- [ ] Set up LLM service (Ollama or API)
- [ ] Deploy backend
- [ ] Deploy frontend
- [ ] Test all endpoints
- [ ] Set up monitoring
- [ ] Configure domain and SSL

## Cost Estimates

### Free Tier (Development)
- Vercel: Free
- Railway: $5/month (database)
- Total: ~$5/month

### With API LLM (Production)
- Vercel: Free
- Railway: $5-10/month
- OpenAI API: ~$20-50/month (depending on usage)
- Total: ~$25-60/month

### Self-Hosted LLM
- VPS with GPU: $50-100/month
- More control, no per-request costs
- Total: ~$50-100/month

## Monitoring

- Add logging with Python's logging module
- Set up error tracking (Sentry recommended)
- Monitor API response times
- Track embedding generation performance

## Security

- Use environment variables for all secrets
- Enable HTTPS only
- Rate limit API endpoints
- Sanitize all user inputs
- Use parameterized SQL queries (already implemented)

## Future Improvements

- Add Redis caching for embeddings
- Implement conversation history
- Add user authentication
- Set up CI/CD pipeline
- Add automated backups
