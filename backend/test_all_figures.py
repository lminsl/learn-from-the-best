#!/usr/bin/env python3
"""
Test chatting with all three MVP figures.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.services.rag import chat


def test_figure(slug: str, name: str, question: str):
    """Test a single figure."""
    print("\n" + "="*60)
    print(f"Testing: {name}")
    print("="*60)
    print(f"Question: {question}\n")

    result = chat(
        figure_slug=slug,
        query=question,
        top_k=3
    )

    if result['success']:
        print(f"✅ {name} responded successfully\n")
        print(f"Response (first 500 chars):\n{result['response'][:500]}...\n")
        print(f"Citations: {len(result['citations'])}")
        for citation in result['citations']:
            print(f"  [{citation['number']}] {citation['source_title']}")
        print(f"\nTop similarity: {result['metadata']['top_passage_similarity']:.4f}")
        return True
    else:
        print(f"✗ {name} failed: {result.get('error')}")
        return False


def main():
    """Test all three figures."""
    print("="*60)
    print("Testing All MVP Figures")
    print("="*60)

    tests = [
        ('marcus-aurelius', 'Marcus Aurelius', 'How should I deal with difficult people?'),
        ('sam-altman', 'Sam Altman', 'What makes a startup successful?'),
        ('paul-graham', 'Paul Graham', 'How do I get good startup ideas?'),
    ]

    results = []
    for slug, name, question in tests:
        success = test_figure(slug, name, question)
        results.append((name, success))

    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)

    all_passed = True
    for name, success in results:
        status = "✓" if success else "✗"
        print(f"{status} {name}")
        if not success:
            all_passed = False

    print("="*60)

    if all_passed:
        print("✅ All figures working correctly!")
        return 0
    else:
        print("✗ Some figures failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
