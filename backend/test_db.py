#!/usr/bin/env python3
"""
Database testing script.
Tests vector similarity search and foreign key constraints.
"""

import os
import psycopg2
from psycopg2.extras import execute_values
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
import numpy as np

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


def test_foreign_key_constraints():
    """Test that foreign key constraints are working."""
    print("\n" + "="*60)
    print("Testing Foreign Key Constraints")
    print("="*60)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Test 1: Try to insert content with non-existent source_id
        print("\n1. Testing content -> source foreign key...")
        try:
            cursor.execute(
                "INSERT INTO content (source_id, text_content) VALUES (99999, 'test')"
            )
            conn.commit()
            print("✗ FAILED: Should have rejected invalid source_id")
        except psycopg2.IntegrityError:
            conn.rollback()
            print("✓ PASSED: Correctly rejected invalid source_id")

        # Test 2: Try to insert source with non-existent figure_id
        print("\n2. Testing source -> figure foreign key...")
        try:
            cursor.execute(
                "INSERT INTO sources (figure_id, source_type, source_tier, title) VALUES (99999, 'test', 'primary', 'test')"
            )
            conn.commit()
            print("✗ FAILED: Should have rejected invalid figure_id")
        except psycopg2.IntegrityError:
            conn.rollback()
            print("✓ PASSED: Correctly rejected invalid figure_id")

        # Test 3: Try to insert embedding with non-existent content_id
        print("\n3. Testing embedding -> content foreign key...")
        try:
            # Create a zero vector with 384 dimensions
            zero_vector = '[' + ','.join(['0'] * 384) + ']'
            cursor.execute(
                f"INSERT INTO embeddings (content_id, embedding) VALUES (99999, '{zero_vector}'::vector)"
            )
            conn.commit()
            print("✗ FAILED: Should have rejected invalid content_id")
        except psycopg2.IntegrityError:
            conn.rollback()
            print("✓ PASSED: Correctly rejected invalid content_id")

        # Test 4: Test CASCADE delete (delete a figure, verify sources/content/embeddings deleted)
        print("\n4. Testing CASCADE delete...")

        # First create a test figure with source, content, and embedding
        cursor.execute("""
            INSERT INTO figures (slug, name, era, bio)
            VALUES ('test-figure', 'Test Figure', 'modern', 'Test bio')
            RETURNING id
        """)
        test_figure_id = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO sources (figure_id, source_type, source_tier, title)
            VALUES (%s, 'test', 'primary', 'Test Source')
            RETURNING id
        """, (test_figure_id,))
        test_source_id = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO content (source_id, text_content)
            VALUES (%s, 'Test content')
            RETURNING id
        """, (test_source_id,))
        test_content_id = cursor.fetchone()[0]

        # Generate a test embedding
        model = SentenceTransformer('all-MiniLM-L6-v2')
        test_embedding = model.encode("Test content")

        cursor.execute("""
            INSERT INTO embeddings (content_id, embedding)
            VALUES (%s, %s)
        """, (test_content_id, test_embedding.tolist()))

        conn.commit()

        # Count records before delete
        cursor.execute("SELECT COUNT(*) FROM sources WHERE figure_id = %s", (test_figure_id,))
        sources_before = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM content WHERE source_id = %s", (test_source_id,))
        content_before = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM embeddings WHERE content_id = %s", (test_content_id,))
        embeddings_before = cursor.fetchone()[0]

        print(f"  Before delete: {sources_before} sources, {content_before} content, {embeddings_before} embeddings")

        # Delete the figure
        cursor.execute("DELETE FROM figures WHERE id = %s", (test_figure_id,))
        conn.commit()

        # Count records after delete
        cursor.execute("SELECT COUNT(*) FROM sources WHERE figure_id = %s", (test_figure_id,))
        sources_after = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM content WHERE source_id = %s", (test_source_id,))
        content_after = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM embeddings WHERE content_id = %s", (test_content_id,))
        embeddings_after = cursor.fetchone()[0]

        print(f"  After delete: {sources_after} sources, {content_after} content, {embeddings_after} embeddings")

        if sources_after == 0 and content_after == 0 and embeddings_after == 0:
            print("✓ PASSED: CASCADE delete worked correctly")
        else:
            print("✗ FAILED: CASCADE delete did not clean up related records")

    finally:
        cursor.close()
        conn.close()

    print("\n✅ Foreign key constraint tests complete!")


def test_vector_similarity_search():
    """Test vector similarity search with embeddings."""
    print("\n" + "="*60)
    print("Testing Vector Similarity Search")
    print("="*60)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Load embedding model
        print("\nLoading sentence-transformers model...")
        model = SentenceTransformer('all-MiniLM-L6-v2')

        # Generate embeddings for all content
        print("Generating embeddings for sample content...")
        cursor.execute("SELECT id, text_content FROM content ORDER BY id")
        content_rows = cursor.fetchall()

        embeddings_to_insert = []
        for content_id, text_content in content_rows:
            embedding = model.encode(text_content)
            embeddings_to_insert.append((content_id, embedding.tolist()))

        # Insert embeddings
        execute_values(
            cursor,
            "INSERT INTO embeddings (content_id, embedding) VALUES %s ON CONFLICT (content_id) DO NOTHING",
            embeddings_to_insert
        )
        conn.commit()
        print(f"✓ Generated and stored {len(embeddings_to_insert)} embeddings")

        # Test 1: Search for Stoic wisdom
        print("\n1. Testing search: 'How should I deal with difficult people?'")
        query = "How should I deal with difficult people?"
        query_embedding = model.encode(query)

        cursor.execute("""
            SELECT
                c.text_content,
                f.name,
                s.title,
                1 - (e.embedding <=> %s::vector) as similarity
            FROM embeddings e
            JOIN content c ON e.content_id = c.id
            JOIN sources s ON c.source_id = s.id
            JOIN figures f ON s.figure_id = f.id
            ORDER BY e.embedding <=> %s::vector
            LIMIT 3
        """, (query_embedding.tolist(), query_embedding.tolist()))

        results = cursor.fetchall()
        print(f"  Found {len(results)} results:")
        for i, (text, figure, source, similarity) in enumerate(results, 1):
            print(f"\n  Result {i} (similarity: {similarity:.4f}):")
            print(f"    Figure: {figure}")
            print(f"    Source: {source}")
            print(f"    Text: {text[:100]}...")

        # Test 2: Search for startup advice
        print("\n2. Testing search: 'How do I get my first users?'")
        query = "How do I get my first users?"
        query_embedding = model.encode(query)

        cursor.execute("""
            SELECT
                c.text_content,
                f.name,
                s.title,
                1 - (e.embedding <=> %s::vector) as similarity
            FROM embeddings e
            JOIN content c ON e.content_id = c.id
            JOIN sources s ON c.source_id = s.id
            JOIN figures f ON s.figure_id = f.id
            ORDER BY e.embedding <=> %s::vector
            LIMIT 3
        """, (query_embedding.tolist(), query_embedding.tolist()))

        results = cursor.fetchall()
        print(f"  Found {len(results)} results:")
        for i, (text, figure, source, similarity) in enumerate(results, 1):
            print(f"\n  Result {i} (similarity: {similarity:.4f}):")
            print(f"    Figure: {figure}")
            print(f"    Source: {source}")
            print(f"    Text: {text[:100]}...")

        # Test 3: Filter by specific figure
        print("\n3. Testing search with figure filter: Marcus Aurelius only")
        query = "What is the key to inner peace?"
        query_embedding = model.encode(query)

        cursor.execute("""
            SELECT
                c.text_content,
                f.name,
                s.title,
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
        print(f"  Found {len(results)} results from Marcus Aurelius:")
        for i, (text, figure, source, similarity) in enumerate(results, 1):
            print(f"\n  Result {i} (similarity: {similarity:.4f}):")
            print(f"    Text: {text[:100]}...")

    finally:
        cursor.close()
        conn.close()

    print("\n✅ Vector similarity search tests complete!")


def main():
    """Run all tests."""
    print("="*60)
    print("Learn From The Best - Database Testing")
    print("="*60)

    test_foreign_key_constraints()
    test_vector_similarity_search()

    print("\n" + "="*60)
    print("✅ All database tests complete!")
    print("="*60)


if __name__ == "__main__":
    main()
