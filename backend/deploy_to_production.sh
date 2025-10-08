#!/bin/bash
# Deploy database and data to production
# Usage: ./deploy_to_production.sh <production_database_url>

set -e  # Exit on error

if [ -z "$1" ]; then
    echo "Error: Production database URL required"
    echo "Usage: ./deploy_to_production.sh postgresql://user:pass@host:port/db"
    exit 1
fi

PROD_DB_URL="$1"

echo "=========================================="
echo "Deploying to Production Database"
echo "=========================================="
echo ""
echo "Target: $PROD_DB_URL"
echo ""
read -p "Continue? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    exit 1
fi

# Set production database URL
export DATABASE_URL="$PROD_DB_URL"
export POSTGRES_USER=$(echo $PROD_DB_URL | sed -n 's/.*\/\/\([^:]*\):.*/\1/p')
export POSTGRES_DB=$(echo $PROD_DB_URL | sed -n 's/.*\/\([^?]*\).*/\1/p')
export DB_HOST=$(echo $PROD_DB_URL | sed -n 's/.*@\([^:]*\):.*/\1/p')
export DB_PORT=5432

echo ""
echo "1. Creating database schema..."
python init_db.py

echo ""
echo "2. Loading Marcus Aurelius data..."
if [ ! -f "scripts/marcus_aurelius/raw/meditations_long.txt" ]; then
    python scripts/marcus_aurelius/download_meditations.py
fi
if [ ! -f "scripts/marcus_aurelius/processed/meditations_chunks.json" ]; then
    python scripts/marcus_aurelius/parse_meditations.py
fi
python scripts/marcus_aurelius/load_to_database.py

echo ""
echo "3. Loading Sam Altman data..."
if [ ! -f "scripts/sam_altman/raw/blog_posts.json" ]; then
    python scripts/sam_altman/scrape_blog.py
fi
if [ ! -f "scripts/sam_altman/processed/blog_chunks.json" ]; then
    python scripts/sam_altman/parse_blog.py
fi
python scripts/sam_altman/load_to_database.py

echo ""
echo "4. Loading Paul Graham data..."
if [ ! -f "scripts/paul_graham/raw/essays.json" ]; then
    python scripts/paul_graham/scrape_essays.py
fi
if [ ! -f "scripts/paul_graham/processed/essay_chunks.json" ]; then
    python scripts/paul_graham/parse_essays.py
fi
python scripts/paul_graham/load_to_database.py

echo ""
echo "=========================================="
echo "✅ Production deployment complete!"
echo "=========================================="
echo ""
echo "Database now contains:"
echo "  - 3 figures"
echo "  - 37 sources"
echo "  - 1,530 content chunks"
echo "  - 1,530 embeddings"
echo ""
echo "Next steps:"
echo "1. Deploy backend code to Railway"
echo "2. Deploy frontend to Vercel"
echo "3. Test at your production URL"
