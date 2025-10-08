#!/usr/bin/env python3
"""
Parse and chunk Sam Altman's blog posts.
"""

import json
import re
from pathlib import Path
from typing import List, Dict


def chunk_post(post: Dict, max_chunk_size: int = 800) -> List[Dict]:
    """
    Chunk a blog post into smaller pieces.

    Args:
        post: Dict with url, title, content
        max_chunk_size: Maximum characters per chunk

    Returns:
        List of chunks with metadata
    """
    content = post['content']
    chunks = []

    # Split by paragraphs first
    paragraphs = [p.strip() for p in content.split('\n') if p.strip()]

    current_chunk = []
    current_length = 0

    for para in paragraphs:
        para_length = len(para)

        # If adding this paragraph exceeds max size and we have content, save chunk
        if current_length + para_length > max_chunk_size and current_chunk:
            chunks.append({
                'text': '\n'.join(current_chunk),
                'metadata': {
                    'source_url': post['url'],
                    'source_title': post['title'],
                    'date': post.get('date'),
                    'chunk_type': 'blog_post'
                }
            })
            current_chunk = []
            current_length = 0

        current_chunk.append(para)
        current_length += para_length + 1  # +1 for newline

    # Add remaining chunk
    if current_chunk:
        chunks.append({
            'text': '\n'.join(current_chunk),
            'metadata': {
                'source_url': post['url'],
                'source_title': post['title'],
                'date': post.get('date'),
                'chunk_type': 'blog_post'
            }
        })

    return chunks


def main():
    """Parse and chunk all blog posts."""
    print("="*60)
    print("Parsing Sam Altman's Blog Posts")
    print("="*60)

    # Read scraped posts
    script_dir = Path(__file__).parent
    input_file = script_dir / "raw" / "blog_posts.json"

    print(f"\nReading from: {input_file}")
    with open(input_file, 'r', encoding='utf-8') as f:
        posts = json.load(f)

    print(f"  Found {len(posts)} posts")

    # Chunk all posts
    print("\nChunking posts...")
    all_chunks = []
    for post in posts:
        chunks = chunk_post(post, max_chunk_size=800)
        all_chunks.extend(chunks)
        print(f"  {post['title'][:50]:50} -> {len(chunks):3} chunks")

    print(f"\n  Total chunks: {len(all_chunks)}")

    # Calculate statistics
    chunk_sizes = [len(chunk['text']) for chunk in all_chunks]
    avg_size = sum(chunk_sizes) / len(chunk_sizes) if chunks else 0
    min_size = min(chunk_sizes) if chunks else 0
    max_size = max(chunk_sizes) if chunks else 0

    print(f"\nChunk statistics:")
    print(f"  Average size: {avg_size:.0f} characters")
    print(f"  Min size: {min_size} characters")
    print(f"  Max size: {max_size} characters")

    # Save chunks
    output_dir = script_dir / "processed"
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "blog_chunks.json"

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_chunks, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Saved chunks to: {output_file}")

    # Display sample chunks
    print("\nSample chunks:")
    for i, chunk in enumerate(all_chunks[:2], 1):
        print(f"\nChunk {i}:")
        print(f"  Title: {chunk['metadata']['source_title']}")
        print(f"  Text: {chunk['text'][:150]}...")

    print("\n" + "="*60)
    print("✅ Parsing complete!")
    print("="*60)


if __name__ == "__main__":
    main()
