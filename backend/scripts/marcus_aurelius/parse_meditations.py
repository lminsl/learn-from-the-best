#!/usr/bin/env python3
"""
Parse Meditations text from Project Gutenberg and chunk it appropriately.
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict

def clean_gutenberg_text(text: str) -> str:
    """Remove Project Gutenberg header and footer."""
    # Find start of actual meditations content
    start_marker = "THE FIRST BOOK"
    start_idx = text.find(start_marker)

    if start_idx < 0:
        raise ValueError("Could not find start of Meditations content")

    # Find end of content
    end_markers = [
        "*** END OF THIS PROJECT GUTENBERG",
        "End of the Project Gutenberg",
        "APPENDIX"
    ]

    end_idx = len(text)
    for marker in end_markers:
        idx = text.find(marker, start_idx)
        if idx > 0:
            end_idx = min(end_idx, idx)

    # Extract content between markers
    content = text[start_idx:end_idx]

    return content.strip()


def parse_into_books(text: str) -> Dict[str, str]:
    """Parse text into books."""
    books = {}

    # Pattern to match book headers (e.g., "THE FIRST BOOK", "THE SECOND BOOK", etc.)
    book_pattern = r"THE\s+(FIRST|SECOND|THIRD|FOURTH|FIFTH|SIXTH|SEVENTH|EIGHTH|NINTH|TENTH|ELEVENTH|TWELFTH)\s+BOOK"

    # Find all book headers
    book_matches = list(re.finditer(book_pattern, text))

    for i, match in enumerate(book_matches):
        book_title = match.group(1) + " BOOK"  # e.g., "FIRST BOOK"
        start_idx = match.end()  # Start after the header line

        # End is either the start of next book or end of text
        end_idx = book_matches[i + 1].start() if i + 1 < len(book_matches) else len(text)

        book_content = text[start_idx:end_idx].strip()
        books[book_title] = book_content

    return books


def roman_to_int(s: str) -> int:
    """Convert Roman numeral to integer."""
    roman_values = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
    total = 0
    prev_value = 0
    for char in reversed(s):
        value = roman_values.get(char, 0)
        if value < prev_value:
            total -= value
        else:
            total += value
        prev_value = value
    return total


def split_into_sections(book_content: str, book_name: str) -> List[Dict]:
    """Split a book into numbered sections."""
    sections = []

    # Pattern to match Roman numeral sections (I., II., III., etc.)
    # Looking for Roman numerals at start of line or after newlines
    section_pattern = r'\n([IVXLC]+)\.\s+'

    # Split text by section numbers
    parts = re.split(section_pattern, '\n' + book_content)

    # Combine section numbers with their content
    for i in range(1, len(parts), 2):
        if i + 1 < len(parts):
            roman_num = parts[i]
            section_text = parts[i + 1].strip()

            if section_text:  # Only add non-empty sections
                sections.append({
                    'book': book_name,
                    'section': roman_to_int(roman_num),
                    'text': section_text
                })

    return sections


def chunk_text(sections: List[Dict], max_chunk_size: int = 1000) -> List[Dict]:
    """
    Chunk text into smaller pieces suitable for embeddings.
    Keep sections together if possible, but split long sections.
    """
    chunks = []

    for section in sections:
        text = section['text']

        # If section is short enough, keep it as one chunk
        if len(text) <= max_chunk_size:
            chunks.append({
                'text': text,
                'metadata': {
                    'book': section['book'],
                    'section': section['section'],
                    'chunk_type': 'complete_section'
                }
            })
        else:
            # Split long sections by sentences
            sentences = re.split(r'(?<=[.!?])\s+', text)
            current_chunk = []
            current_length = 0

            for sentence in sentences:
                sentence_length = len(sentence)

                if current_length + sentence_length > max_chunk_size and current_chunk:
                    # Save current chunk
                    chunks.append({
                        'text': ' '.join(current_chunk),
                        'metadata': {
                            'book': section['book'],
                            'section': section['section'],
                            'chunk_type': 'partial_section'
                        }
                    })
                    current_chunk = []
                    current_length = 0

                current_chunk.append(sentence)
                current_length += sentence_length

            # Add remaining chunk
            if current_chunk:
                chunks.append({
                    'text': ' '.join(current_chunk),
                    'metadata': {
                        'book': section['book'],
                        'section': section['section'],
                        'chunk_type': 'partial_section'
                    }
                })

    return chunks


def main():
    """Parse Meditations and create structured chunks."""
    print("="*60)
    print("Parsing Meditations by Marcus Aurelius")
    print("="*60)

    # Read the downloaded text
    script_dir = Path(__file__).parent
    input_file = script_dir / "raw" / "meditations_long.txt"

    print(f"\nReading from: {input_file}")

    with open(input_file, 'r', encoding='utf-8') as f:
        raw_text = f.read()

    print(f"  Raw text size: {len(raw_text)} characters")

    # Clean Gutenberg formatting
    print("\nCleaning text...")
    cleaned_text = clean_gutenberg_text(raw_text)
    print(f"  Cleaned text size: {len(cleaned_text)} characters")

    # Parse into books
    print("\nParsing into books...")
    books = parse_into_books(cleaned_text)
    print(f"  Found {len(books)} books")

    # Parse each book into sections
    print("\nParsing sections...")
    all_sections = []
    for book_name, book_content in books.items():
        sections = split_into_sections(book_content, book_name)
        all_sections.extend(sections)
        print(f"  {book_name}: {len(sections)} sections")

    print(f"\n  Total sections: {len(all_sections)}")

    # Chunk the text
    print("\nChunking text...")
    chunks = chunk_text(all_sections, max_chunk_size=800)
    print(f"  Created {len(chunks)} chunks")

    # Calculate statistics
    chunk_sizes = [len(chunk['text']) for chunk in chunks]
    avg_size = sum(chunk_sizes) / len(chunk_sizes) if chunks else 0
    min_size = min(chunk_sizes) if chunks else 0
    max_size = max(chunk_sizes) if chunks else 0

    print(f"\nChunk statistics:")
    print(f"  Average size: {avg_size:.0f} characters")
    print(f"  Min size: {min_size} characters")
    print(f"  Max size: {max_size} characters")

    # Save chunks to JSON for inspection
    output_dir = script_dir / "processed"
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "meditations_chunks.json"

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Saved chunks to: {output_file}")

    # Display sample chunks
    print("\nSample chunks:")
    for i, chunk in enumerate(chunks[:3], 1):
        print(f"\nChunk {i}:")
        print(f"  Book: {chunk['metadata']['book']}")
        print(f"  Section: {chunk['metadata']['section']}")
        print(f"  Type: {chunk['metadata']['chunk_type']}")
        print(f"  Text: {chunk['text'][:150]}...")

    print("\n" + "="*60)
    print("✅ Parsing complete!")
    print("="*60)

    return chunks


if __name__ == "__main__":
    main()
