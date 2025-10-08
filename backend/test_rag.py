#!/usr/bin/env python3
"""
Test the RAG pipeline end-to-end.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.rag import test_rag_pipeline
import json


def main():
    """Run RAG pipeline test."""
    print("="*60)
    print("Testing RAG Pipeline")
    print("="*60)
    print()

    result = test_rag_pipeline()

    if result['success']:
        print("✅ RAG Pipeline Test PASSED\n")
        print(f"Figure: {result['figure']['name']}")
        print(f"Query: {result['query']}\n")
        print(f"Response:\n{result['response']}\n")
        print(f"Citations ({len(result['citations'])}):")
        for citation in result['citations']:
            print(f"  [{citation['number']}] {citation['source_title']}")
            if 'location' in citation:
                print(f"      {citation['location']}")
        print(f"\nMetadata:")
        print(f"  Retrieved passages: {result['retrieved_passages']}")
        print(f"  Top similarity: {result['metadata']['top_passage_similarity']:.4f}")
        print(f"  Model: {result['metadata']['model']}")
    else:
        print("✗ RAG Pipeline Test FAILED")
        print(f"Error: {result.get('error', 'Unknown error')}")
        sys.exit(1)

    print("\n" + "="*60)


if __name__ == "__main__":
    main()
