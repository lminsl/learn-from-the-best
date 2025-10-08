#!/usr/bin/env python3
"""
Load parsed Meditations chunks into the database and generate embeddings.
"""

import os
import json
import psycopg2
from psycopg2.extras import execute_values
from sentence_transformers import SentenceTransformer
from pathlib import Path
from dotenv import load_dotenv
from tqdm import tqdm

# Load environment variables
load_dotenv()

# Database configuration
DB_NAME = os.getenv("POSTGRES_DB", "learn_from_the_best")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")


def get_connection():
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


def main():
    """Load Marcus Aurelius data into database."""
    print("="*60)
    print("Loading Marcus Aurelius - Meditations into Database")
    print("="*60)

    # Load chunks from JSON
    script_dir = Path(__file__).parent
    chunks_file = script_dir / "processed" / "meditations_chunks.json"

    print(f"\nLoading chunks from: {chunks_file}")
    with open(chunks_file, 'r', encoding='utf-8') as f:
        chunks = json.load(f)

    print(f"  Found {len(chunks)} chunks")

    # Connect to database
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Get or create Marcus Aurelius figure
        print("\nEnsuring Marcus Aurelius figure exists...")
        cursor.execute(
            "SELECT id FROM figures WHERE slug = 'marcus-aurelius'"
        )
        result = cursor.fetchone()

        if result:
            figure_id = result[0]
            print(f"  ✓ Found existing figure (ID: {figure_id})")
        else:
            print("  ✗ Marcus Aurelius not found in database")
            print("  Please run backend/init_db.py first")
            return

        # Delete existing Meditations source (if any) to avoid duplicates
        print("\nRemoving existing Meditations source (if any)...")
        cursor.execute("""
            DELETE FROM sources
            WHERE figure_id = %s AND title = 'Meditations'
        """, (figure_id,))
        deleted_count = cursor.rowcount
        if deleted_count > 0:
            print(f"  Deleted {deleted_count} existing source(s)")

        conn.commit()

        # Create source record
        print("\nCreating source record...")
        cursor.execute("""
            INSERT INTO sources (
                figure_id, source_type, source_tier, title,
                original_url, publication_date, is_verified, metadata
            ) VALUES (
                %s, 'book', 'primary', 'Meditations',
                'https://www.gutenberg.org/ebooks/2680',
                '180-01-01', true,
                '{"translator": "George Long", "original_language": "Ancient Greek", "publisher": "Project Gutenberg"}'::jsonb
            )
            RETURNING id
        """, (figure_id,))

        source_id = cursor.fetchone()[0]
        conn.commit()
        print(f"  ✓ Created source (ID: {source_id})")

        # Insert content chunks
        print(f"\nInserting {len(chunks)} content chunks...")
        content_values = []
        for i, chunk in enumerate(chunks, 1):
            content_values.append((
                source_id,
                chunk['text'],
                i,  # sequence_order
                json.dumps(chunk['metadata'])
            ))

        execute_values(
            cursor,
            """
            INSERT INTO content (source_id, text_content, sequence_order, metadata)
            VALUES %s
            """,
            content_values
        )
        conn.commit()
        print(f"  ✓ Inserted {len(chunks)} content chunks")

        # Get the content IDs we just inserted
        cursor.execute("""
            SELECT id, text_content
            FROM content
            WHERE source_id = %s
            ORDER BY sequence_order
        """, (source_id,))

        content_rows = cursor.fetchall()
        print(f"  Retrieved {len(content_rows)} content rows")

        # Generate embeddings
        print(f"\nGenerating embeddings...")
        print("  Loading sentence-transformers model...")
        model = SentenceTransformer('all-MiniLM-L6-v2')

        embeddings_to_insert = []
        print("  Generating embeddings for each chunk...")
        for content_id, text_content in tqdm(content_rows, desc="  Progress"):
            embedding = model.encode(text_content)
            embeddings_to_insert.append((content_id, embedding.tolist()))

        # Insert embeddings
        print(f"\n  Inserting {len(embeddings_to_insert)} embeddings...")
        execute_values(
            cursor,
            """
            INSERT INTO embeddings (content_id, embedding)
            VALUES %s
            """,
            embeddings_to_insert
        )
        conn.commit()
        print(f"  ✓ Inserted {len(embeddings_to_insert)} embeddings")

        # Verify the data
        print("\nVerifying data...")
        cursor.execute("""
            SELECT COUNT(*)
            FROM content c
            JOIN sources s ON c.source_id = s.id
            WHERE s.figure_id = %s
        """, (figure_id,))
        content_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM embeddings e
            JOIN content c ON e.content_id = c.id
            JOIN sources s ON c.source_id = s.id
            WHERE s.figure_id = %s
        """, (figure_id,))
        embedding_count = cursor.fetchone()[0]

        print(f"  Content chunks: {content_count}")
        print(f"  Embeddings: {embedding_count}")

        # Test a sample query
        print("\nTesting vector similarity search...")
        query = "How should I deal with difficult people?"
        query_embedding = model.encode(query)

        cursor.execute("""
            SELECT
                c.text_content,
                c.metadata,
                1 - (e.embedding <=> %s::vector) as similarity
            FROM embeddings e
            JOIN content c ON e.content_id = c.id
            JOIN sources s ON c.source_id = s.id
            JOIN figures f ON s.figure_id = f.id
            WHERE f.slug = 'marcus-aurelius'
            ORDER BY e.embedding <=> %s::vector
            LIMIT 3
        """, (query_embedding.tolist(), query_embedding.tolist()))

        results = cursor.fetchall()
        print(f"\n  Query: '{query}'")
        print(f"  Top 3 results:\n")
        for i, (text, metadata, similarity) in enumerate(results, 1):
            meta = json.loads(metadata) if isinstance(metadata, str) else metadata
            print(f"  {i}. Similarity: {similarity:.4f}")
            print(f"     Book: {meta.get('book')}, Section: {meta.get('section')}")
            print(f"     Text: {text[:100]}...\n")

    finally:
        cursor.close()
        conn.close()

    print("="*60)
    print("✅ Marcus Aurelius data successfully loaded!")
    print("="*60)


if __name__ == "__main__":
    main()
