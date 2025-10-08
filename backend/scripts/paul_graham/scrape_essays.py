#!/usr/bin/env python3
"""
Scrape essays from paulgraham.com
"""

import requests
from bs4 import BeautifulSoup
import json
from pathlib import Path
import time

BASE_URL = "http://www.paulgraham.com"


def get_essay_links():
    """Get all essay links from the articles page."""
    print("Fetching essay index...")

    # Known popular essays to scrape
    # These are some of Paul Graham's most influential essays
    known_essays = [
        {'url': f'{BASE_URL}/start.html', 'title': 'How to Start a Startup'},
        {'url': f'{BASE_URL}/ds.html', 'title': 'Do Things that Don\'t Scale'},
        {'url': f'{BASE_URL}/startupideas.html', 'title': 'How to Get Startup Ideas'},
        {'url': f'{BASE_URL}/before.html', 'title': 'Before the Startup'},
        {'url': f'{BASE_URL}/genius.html', 'title': 'The Bus Ticket Theory of Genius'},
        {'url': f'{BASE_URL}/greatwork.html', 'title': 'How to Do Great Work'},
        {'url': f'{BASE_URL}/growth.html', 'title': 'Startup = Growth'},
        {'url': f'{BASE_URL}/fundraising.html', 'title': 'How to Raise Money'},
        {'url': f'{BASE_URL}/fr.html', 'title': 'Fundraising Survival Guide'},
        {'url': f'{BASE_URL}/13sentences.html', 'title': '13 Sentences About Startups'},
        {'url': f'{BASE_URL}/really.html', 'title': 'What Startups Are Really Like'},
        {'url': f'{BASE_URL}/hiring.html', 'title': 'How to Hire'},
        {'url': f'{BASE_URL}/startuplessons.html', 'title': 'The Hardest Lessons for Startups to Learn'},
        {'url': f'{BASE_URL}/ambitious.html', 'title': 'Frighteningly Ambitious Startup Ideas'},
        {'url': f'{BASE_URL}/mean.html', 'title': 'Mean People Fail'},
        {'url': f'{BASE_URL}/foundervisa.html', 'title': 'The Founder Visa'},
        {'url': f'{BASE_URL}/word.html', 'title': 'Write Like You Talk'},
        {'url': f'{BASE_URL}/talk.html', 'title': 'Writing and Speaking'},
        {'url': f'{BASE_URL}/useful.html', 'title': 'How to Write Usefully'},
        {'url': f'{BASE_URL}/think.html', 'title': 'How to Think for Yourself'},
        {'url': f'{BASE_URL}/founder.html', 'title': 'What We Look for in Founders'},
        {'url': f'{BASE_URL}/ambitious.html', 'title': 'Frighteningly Ambitious Startup Ideas'},
        {'url': f'{BASE_URL}/cities.html', 'title': 'Cities and Ambition'},
        {'url': f'{BASE_URL}/love.html', 'title': 'How to Do What You Love'},
        {'url': f'{BASE_URL}/taste.html', 'title': 'Taste for Makers'},
    ]

    return known_essays


def scrape_essay(url):
    """Scrape a single essay."""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        # Paul Graham's essays have a very simple structure
        # Usually in a table with specific formatting

        # Try to find the main content
        # Remove scripts, styles, and images
        for tag in soup.find_all(['script', 'style', 'img']):
            tag.decompose()

        # The essays are usually in font tags or table cells
        content = soup.get_text(separator='\n', strip=True)

        # Clean up the content
        lines = [line.strip() for line in content.split('\n') if line.strip()]

        # Remove navigation and footer lines
        # Paul Graham's site has minimal navigation
        content_lines = []
        for line in lines:
            # Skip very short lines that are likely navigation
            if len(line) > 30 or line.endswith('.'):
                content_lines.append(line)

        content = '\n'.join(content_lines)

        # Extract title from URL or first line
        title = url.split('/')[-1].replace('.html', '').replace('-', ' ').title()

        return {
            'url': url,
            'title': title,
            'content': content,
            'length': len(content)
        }

    except Exception as e:
        print(f"  Error scraping {url}: {e}")
        return None


def main():
    """Scrape Paul Graham's essays."""
    print("="*60)
    print("Scraping Paul Graham's Essays")
    print("="*60)

    # Create output directory
    script_dir = Path(__file__).parent
    output_dir = script_dir / "raw"
    output_dir.mkdir(exist_ok=True)

    # Get essay links
    essay_links = get_essay_links()
    print(f"\nScraping {len(essay_links)} essays")

    # Scrape each essay
    essays = []
    for i, essay_link in enumerate(essay_links, 1):
        print(f"{i}/{len(essay_links)}: {essay_link['title'][:50]}...")

        essay_data = scrape_essay(essay_link['url'])
        if essay_data and essay_data['content']:
            essays.append(essay_data)
            print(f"  ✓ {len(essay_data['content'])} characters")
        else:
            print(f"  ✗ Failed or empty")

        time.sleep(0.5)  # Be respectful, rate limit

    # Save to JSON
    output_file = output_dir / "essays.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(essays, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Saved {len(essays)} essays to {output_file}")

    # Statistics
    total_chars = sum(essay['length'] for essay in essays)
    avg_length = total_chars / len(essays) if essays else 0

    print(f"\nStatistics:")
    print(f"  Total essays: {len(essays)}")
    print(f"  Total characters: {total_chars:,}")
    print(f"  Average length: {avg_length:,.0f} characters")

    print("\n" + "="*60)
    print("✅ Essay scraping complete!")
    print("="*60)


if __name__ == "__main__":
    main()
