"""
LLM integration service using OpenAI API (for production deployment).

Use this instead of llm.py when deploying to Railway/Vercel
since Ollama requires GPU and is difficult to host.

To use:
1. pip install openai
2. Set OPENAI_API_KEY environment variable
3. Replace imports: from .llm_openai import generate_response
"""

import os
from openai import OpenAI
from typing import Dict, Optional
from dotenv import load_dotenv

load_dotenv()

# OpenAI configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")

# Initialize client
client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None


def generate_response(
    figure_system_prompt: str,
    context: str,
    query: str,
    model: Optional[str] = None
) -> Dict:
    """
    Generate a response using OpenAI API.

    Args:
        figure_system_prompt: The system prompt for the specific figure
        context: Retrieved context from vector search
        query: User's question
        model: Optional model name (defaults to OPENAI_MODEL)

    Returns:
        Dict with response text and metadata
    """
    if not client:
        return {
            'success': False,
            'error': 'OpenAI API key not configured',
            'response': None
        }

    if model is None:
        model = OPENAI_MODEL

    # Format the full prompt
    full_system_prompt = figure_system_prompt.replace("{context}", context)
    full_system_prompt = full_system_prompt.replace("{query}", query)

    try:
        # Call OpenAI
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    'role': 'system',
                    'content': full_system_prompt
                },
                {
                    'role': 'user',
                    'content': query
                }
            ],
            temperature=0.0,  # Deterministic responses
            max_tokens=1000
        )

        return {
            'success': True,
            'response': response.choices[0].message.content,
            'model': model,
            'tokens': {
                'prompt': response.usage.prompt_tokens,
                'completion': response.usage.completion_tokens,
                'total': response.usage.total_tokens
            }
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'response': None
        }


def extract_citations(response_text: str) -> Dict:
    """
    Extract citation references from response text (e.g., [1], [2]).

    Args:
        response_text: The LLM's response

    Returns:
        Dict with cleaned text and list of citation numbers found
    """
    import re

    # Find all [1], [2], etc. patterns
    citation_pattern = r'\[(\d+)\]'
    citations = re.findall(citation_pattern, response_text)

    return {
        'text': response_text,
        'citations_used': [int(c) for c in citations]
    }


def test_openai_connection() -> Dict:
    """
    Test if OpenAI API is configured and accessible.

    Returns:
        Dict with connection status
    """
    if not client:
        return {
            'success': False,
            'error': 'OPENAI_API_KEY not set',
            'message': 'OpenAI API not configured'
        }

    try:
        # Try a simple API call
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "test"}],
            max_tokens=5
        )

        return {
            'success': True,
            'message': 'OpenAI API is working',
            'model': 'gpt-3.5-turbo'
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'message': 'OpenAI API call failed'
        }
