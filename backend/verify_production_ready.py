#!/usr/bin/env python3
"""
Verify the application is production ready.
Checks database, embeddings, API, and all figures.
"""

import os
import sys
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# Database configuration
DB_NAME = os.getenv("POSTGRES_DB", "learn_from_the_best")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

def get_db_connection():
    """Get database connection."""
    conn_params = {
        "dbname": DB_NAME,
        "user": DB_USER,
        "host": DB_HOST,
        "port": DB_PORT
    }
    if DB_PASSWORD:
        conn_params["password"] = DB_PASSWORD
    return psycopg2.connect(**conn_params)


def check_database():
    """Check database connectivity and schema."""
    print("\n" + "="*60)
    print("Checking Database")
    print("="*60)

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Check tables exist
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE'
            ORDER BY table_name
        """)
        tables = [row[0] for row in cursor.fetchall()]

        required_tables = ['figures', 'sources', 'content', 'embeddings']
        for table in required_tables:
            if table in tables:
                print(f"✓ Table '{table}' exists")
            else:
                print(f"✗ Table '{table}' missing")
                return False

        # Check pgvector extension
        cursor.execute("""
            SELECT 1 FROM pg_extension WHERE extname = 'vector'
        """)
        if cursor.fetchone():
            print(f"✓ pgvector extension enabled")
        else:
            print(f"✗ pgvector extension not enabled")
            return False

        cursor.close()
        conn.close()
        return True

    except Exception as e:
        print(f"✗ Database error: {e}")
        return False


def check_figures():
    """Check all figures have data."""
    print("\n" + "="*60)
    print("Checking Figures")
    print("="*60)

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get all figures
        cursor.execute("""
            SELECT
                f.id,
                f.slug,
                f.name,
                COUNT(DISTINCT s.id) as source_count,
                COUNT(DISTINCT c.id) as content_count,
                COUNT(DISTINCT e.id) as embedding_count
            FROM figures f
            LEFT JOIN sources s ON f.id = s.figure_id
            LEFT JOIN content c ON s.id = c.source_id
            LEFT JOIN embeddings e ON c.id = e.content_id
            GROUP BY f.id, f.slug, f.name
            ORDER BY f.id
        """)

        all_ready = True
        for row in cursor.fetchall():
            fig_id, slug, name, sources, content, embeddings = row
            status = "✓" if content > 0 and embeddings > 0 else "✗"
            print(f"{status} {name} ({slug})")
            print(f"    Sources: {sources}, Content: {content}, Embeddings: {embeddings}")

            if content == 0 or embeddings == 0:
                all_ready = False

        cursor.close()
        conn.close()
        return all_ready

    except Exception as e:
        print(f"✗ Error checking figures: {e}")
        return False


def check_services():
    """Check required services."""
    print("\n" + "="*60)
    print("Checking Services")
    print("="*60)

    # Check Ollama
    try:
        import ollama
        models_response = ollama.list()
        model_list = []
        if isinstance(models_response, dict) and 'models' in models_response:
            model_list = [m.get('name', m.get('model', 'unknown')) for m in models_response['models']]
        print(f"✓ Ollama is running")
        print(f"  Available models: {model_list}")
    except Exception as e:
        print(f"⚠ Ollama not accessible: {e}")
        print(f"  (Can use OpenAI API instead for production)")
        # Don't return False, Ollama is optional in production

    # Check sentence-transformers
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')
        print(f"✓ Sentence-transformers loaded")
    except Exception as e:
        print(f"✗ Sentence-transformers error: {e}")
        return False

    return True


def check_api():
    """Check API endpoints."""
    print("\n" + "="*60)
    print("Checking API")
    print("="*60)

    try:
        import requests

        # Check health endpoint
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✓ API health check passed")
        else:
            print(f"✗ API health check failed: {response.status_code}")
            return False

        # Check figures endpoint
        response = requests.get("http://localhost:8000/api/figures", timeout=5)
        if response.status_code == 200:
            figures = response.json()
            print(f"✓ Figures endpoint working ({len(figures)} figures)")
        else:
            print(f"✗ Figures endpoint failed: {response.status_code}")
            return False

        return True

    except requests.exceptions.ConnectionError:
        print("✗ API server not running")
        print("  Start with: cd backend && uvicorn app.main:app --reload")
        return False
    except Exception as e:
        print(f"✗ API error: {e}")
        return False


def main():
    """Run all checks."""
    print("="*60)
    print("Production Readiness Check")
    print("="*60)

    all_checks_passed = True

    # Run checks
    if not check_database():
        all_checks_passed = False

    if not check_figures():
        all_checks_passed = False

    if not check_services():
        all_checks_passed = False

    # API check is optional (may not be running)
    print("\nOptional: API check (skipped if not running)")
    check_api()

    # Final result
    print("\n" + "="*60)
    if all_checks_passed:
        print("✅ All critical checks passed!")
        print("Application is ready for deployment")
    else:
        print("✗ Some checks failed")
        print("Fix issues before deploying")
        sys.exit(1)

    print("="*60)

    # Summary
    print("\nQuick Stats:")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM figures")
        figures = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM sources")
        sources = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM content")
        content = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM embeddings")
        embeddings = cursor.fetchone()[0]

        print(f"  Figures: {figures}")
        print(f"  Sources: {sources}")
        print(f"  Content chunks: {content}")
        print(f"  Embeddings: {embeddings}")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"  Could not get stats: {e}")


if __name__ == "__main__":
    main()
