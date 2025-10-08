#!/usr/bin/env python3
"""
Load Sam Altman's blog content into the database and generate embeddings.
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
    """Load Sam Altman data into database."""
    print("="*60)
    print("Loading Sam Altman - Blog Posts into Database")
    print("="*60)

    # Load chunks from JSON
    script_dir = Path(__file__).parent
    chunks_file = script_dir / "processed" / "blog_chunks.json"

    print(f"\nLoading chunks from: {chunks_file}")
    with open(chunks_file, 'r', encoding='utf-8') as f:
        chunks = json.load(f)

    print(f"  Found {len(chunks)} chunks")

    # Connect to database
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Get or create Sam Altman figure
        print("\nEnsuring Sam Altman figure exists...")
        cursor.execute(
            "SELECT id FROM figures WHERE slug = 'sam-altman'"
        )
        result = cursor.fetchone()

        if result:
            figure_id = result[0]
            print(f"  ✓ Found existing figure (ID: {figure_id})")
        else:
            print("  ✗ Sam Altman not found in database")
            print("  Please run backend/init_db.py first")
            return

        # Delete existing blog sources (if any) to avoid duplicates
        print("\nRemoving existing blog sources (if any)...")
        cursor.execute("""
            DELETE FROM sources
            WHERE figure_id = %s AND source_type = 'blog_post'
        """, (figure_id,))
        deleted_count = cursor.rowcount
        if deleted_count > 0:
            print(f"  Deleted {deleted_count} existing source(s)")

        conn.commit()

        # Group chunks by source URL to create source records
        from collections import defaultdict
        chunks_by_source = defaultdict(list)

        for chunk in chunks:
            url = chunk['metadata']['source_url']
            chunks_by_source[url].append(chunk)

        # Create source records and insert content
        print(f"\nCreating source records for {len(chunks_by_source)} blog posts...")

        all_content_rows = []

        for url, source_chunks in chunks_by_source.items():
            # Create source record
            first_chunk = source_chunks[0]
            title = first_chunk['metadata']['source_title']

            cursor.execute("""
                INSERT INTO sources (
                    figure_id, source_type, source_tier, title,
                    original_url, is_verified, metadata
                ) VALUES (
                    %s, 'blog_post', 'primary', %s,
                    %s, true,
                    '{"platform": "blog.samaltman.com"}'::jsonb
                )
                RETURNING id
            """, (figure_id, title, url))

            source_id = cursor.fetchone()[0]

            # Insert content chunks for this source
            content_values = []
            for i, chunk in enumerate(source_chunks, 1):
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
                RETURNING id, text_content
                """,
                content_values
            )

            # Get the inserted content IDs
            rows = cursor.fetchall()
            all_content_rows.extend(rows)

        conn.commit()
        print(f"  ✓ Created {len(chunks_by_source)} sources")
        print(f"  ✓ Inserted {len(all_content_rows)} content chunks")

        # Generate embeddings
        print(f"\nGenerating embeddings...")
        print("  Loading sentence-transformers model...")
        model = SentenceTransformer('all-MiniLM-L6-v2')

        embeddings_to_insert = []
        print("  Generating embeddings for each chunk...")
        for content_id, text_content in tqdm(all_content_rows, desc="  Progress"):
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
        query = "How do I get my first startup customers?"
        query_embedding = model.encode(query)

        cursor.execute("""
            SELECT
                c.text_content,
                c.metadata,
                s.title,
                1 - (e.embedding <=> %s::vector) as similarity
            FROM embeddings e
            JOIN content c ON e.content_id = c.id
            JOIN sources s ON c.source_id = s.id
            JOIN figures f ON s.figure_id = f.id
            WHERE f.slug = 'sam-altman'
            ORDER BY e.embedding <=> %s::vector
            LIMIT 3
        """, (query_embedding.tolist(), query_embedding.tolist()))

        results = cursor.fetchall()
        print(f"\n  Query: '{query}'")
        print(f"  Top 3 results:\n")
        for i, (text, metadata, source_title, similarity) in enumerate(results, 1):
            print(f"  {i}. Similarity: {similarity:.4f}")
            print(f"     Source: {source_title}")
            print(f"     Text: {text[:100]}...\n")

    finally:
        cursor.close()
        conn.close()

    print("="*60)
    print("✅ Sam Altman data successfully loaded!")
    print("="*60)


if __name__ == "__main__":
    main()
