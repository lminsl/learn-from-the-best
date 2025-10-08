"""
RAG (Retrieval-Augmented Generation) pipeline.
Combines retrieval and generation for contextual responses.
"""

import os
import psycopg2
from typing import Dict, List, Optional
from dotenv import load_dotenv

from .embeddings import generate_embedding
from .retrieval import retrieve_relevant_passages, format_context, get_citation_info
from .llm import generate_response, extract_citations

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


def get_figure_by_slug(slug: str) -> Optional[Dict]:
    """
    Get figure information from database.

    Args:
        slug: Figure slug (e.g., 'marcus-aurelius')

    Returns:
        Dict with figure info or None if not found
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, slug, name, bio, system_prompt
            FROM figures
            WHERE slug = %s
        """, (slug,))

        row = cursor.fetchone()
        if not row:
            return None

        return {
            'id': row[0],
            'slug': row[1],
            'name': row[2],
            'bio': row[3],
            'system_prompt': row[4]
        }

    finally:
        cursor.close()
        conn.close()


def chat(
    figure_slug: str,
    query: str,
    top_k: int = 5,
    min_similarity: float = 0.4
) -> Dict:
    """
    Main RAG pipeline: retrieve context and generate response.

    Args:
        figure_slug: The figure to chat with (e.g., 'marcus-aurelius')
        query: User's question
        top_k: Number of passages to retrieve
        min_similarity: Minimum similarity threshold

    Returns:
        Dict with response, citations, and metadata
    """
    # Step 1: Get figure information
    figure = get_figure_by_slug(figure_slug)
    if not figure:
        return {
            'success': False,
            'error': f"Figure '{figure_slug}' not found"
        }

    # Step 2: Generate query embedding
    try:
        query_embedding = generate_embedding(query)
    except Exception as e:
        return {
            'success': False,
            'error': f"Failed to generate query embedding: {str(e)}"
        }

    # Step 3: Retrieve relevant passages
    try:
        passages = retrieve_relevant_passages(
            query_embedding=query_embedding,
            figure_slug=figure_slug,
            top_k=top_k,
            min_similarity=min_similarity
        )

        if not passages:
            return {
                'success': False,
                'error': "No relevant context found for this query"
            }

    except Exception as e:
        return {
            'success': False,
            'error': f"Failed to retrieve passages: {str(e)}"
        }

    # Step 4: Format context for LLM
    context = format_context(passages)

    # Step 5: Generate response using LLM
    try:
        llm_result = generate_response(
            figure_system_prompt=figure['system_prompt'],
            context=context,
            query=query
        )

        if not llm_result['success']:
            return {
                'success': False,
                'error': f"LLM generation failed: {llm_result.get('error', 'Unknown error')}"
            }

    except Exception as e:
        return {
            'success': False,
            'error': f"Failed to generate response: {str(e)}"
        }

    # Step 6: Extract citations from response
    response_with_citations = extract_citations(llm_result['response'])

    # Step 7: Get citation details
    citations = get_citation_info(passages)

    # Return complete result
    return {
        'success': True,
        'figure': {
            'slug': figure['slug'],
            'name': figure['name']
        },
        'query': query,
        'response': response_with_citations['text'],
        'citations': citations,
        'citations_used': response_with_citations['citations_used'],
        'retrieved_passages': len(passages),
        'metadata': {
            'model': llm_result.get('model'),
            'tokens': llm_result.get('tokens'),
            'top_passage_similarity': passages[0]['similarity'] if passages else 0
        }
    }


def test_rag_pipeline() -> Dict:
    """
    Test the RAG pipeline with a sample query.

    Returns:
        Dict with test results
    """
    test_query = "How should I deal with difficult people?"
    test_figure = "marcus-aurelius"

    print(f"Testing RAG pipeline with: '{test_query}'")
    print(f"Figure: {test_figure}\n")

    result = chat(
        figure_slug=test_figure,
        query=test_query,
        top_k=3
    )

    return result
