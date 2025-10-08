"""
LLM integration service using Ollama.
"""

import os
import ollama
from typing import Dict, Optional
from dotenv import load_dotenv

load_dotenv()

# Ollama configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")


def generate_response(
    figure_system_prompt: str,
    context: str,
    query: str,
    model: Optional[str] = None
) -> Dict:
    """
    Generate a response using Ollama LLM.

    Args:
        figure_system_prompt: The system prompt for the specific figure
        context: Retrieved context from vector search
        query: User's question
        model: Optional model name (defaults to OLLAMA_MODEL)

    Returns:
        Dict with response text and metadata
    """
    if model is None:
        model = OLLAMA_MODEL

    # Format the full prompt
    # Replace placeholders in system prompt
    full_system_prompt = figure_system_prompt.replace("{context}", context)
    full_system_prompt = full_system_prompt.replace("{query}", query)

    try:
        # Call Ollama with temperature=0 for consistent, deterministic responses
        response = ollama.chat(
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
            options={
                'temperature': 0.0
            }
        )

        return {
            'success': True,
            'response': response['message']['content'],
            'model': model,
            'tokens': {
                'prompt': response.get('prompt_eval_count', 0),
                'completion': response.get('eval_count', 0)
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


def test_ollama_connection() -> Dict:
    """
    Test if Ollama is running and accessible.

    Returns:
        Dict with connection status
    """
    try:
        # Try to list models
        models = ollama.list()

        return {
            'success': True,
            'available_models': [m['name'] for m in models.get('models', [])],
            'message': 'Ollama is running'
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'message': 'Ollama is not accessible'
        }
