#!/usr/bin/env python3
"""
Download Meditations by Marcus Aurelius from Project Gutenberg.
"""

import os
import requests
from pathlib import Path

# Project Gutenberg URLs for Meditations
# Using multiple translations for better coverage
SOURCES = [
    {
        "url": "https://www.gutenberg.org/files/2680/2680-0.txt",
        "translator": "George Long",
        "filename": "meditations_long.txt"
    },
    # Additional translations can be added here
]

def download_text(url, output_path):
    """Download text file from URL."""
    print(f"Downloading from {url}...")

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(response.text)

        print(f"✓ Downloaded to {output_path}")
        print(f"  Size: {len(response.text)} characters")
        return True

    except Exception as e:
        print(f"✗ Error downloading: {e}")
        return False


def main():
    """Download all sources."""
    print("="*60)
    print("Downloading Meditations by Marcus Aurelius")
    print("="*60)

    # Create output directory
    script_dir = Path(__file__).parent
    output_dir = script_dir / "raw"
    output_dir.mkdir(exist_ok=True)

    print(f"\nOutput directory: {output_dir}")

    # Download each source
    success_count = 0
    for source in SOURCES:
        print(f"\n{source['translator']} translation:")
        output_path = output_dir / source['filename']

        if download_text(source['url'], output_path):
            success_count += 1

    print("\n" + "="*60)
    print(f"✅ Downloaded {success_count}/{len(SOURCES)} sources")
    print("="*60)


if __name__ == "__main__":
    main()
