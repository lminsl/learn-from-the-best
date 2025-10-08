"""
Vector similarity search and retrieval service.
"""

import os
import psycopg2
from typing import List, Dict, Optional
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


def retrieve_relevant_passages(
    query_embedding: List[float],
    figure_slug: Optional[str] = None,
    top_k: int = 5,
    min_similarity: float = 0.0
) -> List[Dict]:
    """
    Retrieve relevant passages from the database using vector similarity.

    Args:
        query_embedding: The query embedding vector
        figure_slug: Optional filter by specific figure (e.g., 'marcus-aurelius')
        top_k: Number of results to return
        min_similarity: Minimum similarity threshold (0-1)

    Returns:
        List of dicts containing passage info and metadata
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Build query with optional figure filter
        query = """
            SELECT
                c.id as content_id,
                c.text_content,
                c.metadata as content_metadata,
                f.id as figure_id,
                f.slug as figure_slug,
                f.name as figure_name,
                s.id as source_id,
                s.title as source_title,
                s.source_type,
                s.source_tier,
                s.original_url,
                1 - (e.embedding <=> %s::vector) as similarity
            FROM embeddings e
            JOIN content c ON e.content_id = c.id
            JOIN sources s ON c.source_id = s.id
            JOIN figures f ON s.figure_id = f.id
        """

        params = [query_embedding]

        # Add figure filter if specified
        if figure_slug:
            query += " WHERE f.slug = %s"
            params.append(figure_slug)

        # Order by similarity and limit
        query += """
            ORDER BY e.embedding <=> %s::vector
            LIMIT %s
        """
        params.extend([query_embedding, top_k])

        cursor.execute(query, params)
        rows = cursor.fetchall()

        # Format results
        results = []
        for row in rows:
            similarity = row[11]

            # Skip if below threshold
            if similarity < min_similarity:
                continue

            results.append({
                'content_id': row[0],
                'text': row[1],
                'content_metadata': row[2],
                'figure': {
                    'id': row[3],
                    'slug': row[4],
                    'name': row[5]
                },
                'source': {
                    'id': row[6],
                    'title': row[7],
                    'type': row[8],
                    'tier': row[9],
                    'url': row[10]
                },
                'similarity': similarity
            })

        return results

    finally:
        cursor.close()
        conn.close()


def format_context(passages: List[Dict]) -> str:
    """
    Format retrieved passages into a context string for the LLM.

    Args:
        passages: List of passage dicts from retrieve_relevant_passages

    Returns:
        Formatted context string
    """
    if not passages:
        return "No relevant context found."

    context_parts = []
    for i, passage in enumerate(passages, 1):
        meta = passage['content_metadata']
        source_info = f"{passage['source']['title']}"

        # Add book/section info if available
        if isinstance(meta, dict):
            if 'book' in meta and 'section' in meta:
                source_info += f" - {meta['book']}, Section {meta['section']}"

        context_parts.append(
            f"[{i}] Source: {source_info}\n"
            f"Text: {passage['text']}\n"
        )

    return "\n".join(context_parts)


def get_citation_info(passages: List[Dict]) -> List[Dict]:
    """
    Extract citation information from passages for footnotes.

    Args:
        passages: List of passage dicts from retrieve_relevant_passages

    Returns:
        List of citation dicts with footnote numbers
    """
    citations = []
    for i, passage in enumerate(passages, 1):
        meta = passage['content_metadata']
        citation = {
            'number': i,
            'source_title': passage['source']['title'],
            'source_url': passage['source']['url'],
            'source_type': passage['source']['type'],
            'figure_name': passage['figure']['name']
        }

        # Add specific location if available
        if isinstance(meta, dict):
            if 'book' in meta and 'section' in meta:
                citation['location'] = f"{meta['book']}, Section {meta['section']}"

        citations.append(citation)

    return citations
