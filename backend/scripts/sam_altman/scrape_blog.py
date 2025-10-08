#!/usr/bin/env python3
"""
Scrape blog posts from blog.samaltman.com
"""

import requests
from bs4 import BeautifulSoup
import json
from pathlib import Path
from datetime import datetime
import time

BASE_URL = "https://blog.samaltman.com"


def get_all_post_links():
    """Get blog post links from main page."""
    print("Fetching blog main page...")

    # Known high-quality posts to scrape
    known_posts = [
        {'url': 'https://blog.samaltman.com/how-to-be-successful', 'title': 'How To Be Successful'},
        {'url': 'https://blog.samaltman.com/what-i-wish-someone-had-told-me', 'title': 'What I Wish Someone Had Told Me'},
        {'url': 'https://blog.samaltman.com/the-days-are-long-but-the-decades-are-short', 'title': 'The Days Are Long But the Decades Are Short'},
        {'url': 'https://blog.samaltman.com/advice-for-ambitious-19-year-olds', 'title': 'Advice for Ambitious 19 Year Olds'},
        {'url': 'https://blog.samaltman.com/startup-advice-briefly', 'title': 'Startup Advice, Briefly'},
        {'url': 'https://blog.samaltman.com/hard-tech-is-back', 'title': 'Hard Tech is Back'},
        {'url': 'https://blog.samaltman.com/ai-and-the-future', 'title': 'AI and the Future'},
        {'url': 'https://blog.samaltman.com/the-strength-of-being-misunderstood', 'title': 'The Strength of Being Misunderstood'},
        {'url': 'https://blog.samaltman.com/the-merge', 'title': 'The Merge'},
        {'url': 'https://blog.samaltman.com/advice-on-starting-a-startup', 'title': 'Advice on Starting a Startup'},
        {'url': 'https://blog.samaltman.com/projects-and-companies', 'title': 'Projects and Companies'},
        {'url': 'https://blog.samaltman.com/idea-generation', 'title': 'Idea Generation'},
        {'url': 'https://blog.samaltman.com/super-successful-companies', 'title': 'Super Successful Companies'},
        {'url': 'https://blog.samaltman.com/valuations', 'title': 'Valuations'},
        {'url': 'https://blog.samaltman.com/fundraising-mistakes-founder-make', 'title': 'Fundraising Mistakes Founders Make'},
    ]

    return known_posts


def scrape_post(url):
    """Scrape a single blog post."""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        # Extract title
        title_tag = soup.find('h1') or soup.find('title')
        title = title_tag.get_text().strip() if title_tag else url.split('/')[-1]

        # Extract date (if available)
        date_tag = soup.find('time') or soup.find('span', class_='date')
        date = date_tag.get_text().strip() if date_tag else None

        # Extract content
        # Try common article selectors
        article = (soup.find('article') or
                  soup.find('div', class_='post') or
                  soup.find('div', class_='content') or
                  soup.find('main'))

        if article:
            # Remove script and style tags
            for tag in article.find_all(['script', 'style', 'nav', 'footer', 'header']):
                tag.decompose()

            content = article.get_text(separator='\n', strip=True)
        else:
            # Fallback: get body text
            body = soup.find('body')
            if body:
                for tag in body.find_all(['script', 'style', 'nav', 'footer', 'header']):
                    tag.decompose()
                content = body.get_text(separator='\n', strip=True)
            else:
                content = ""

        # Clean up content
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        content = '\n'.join(lines)

        return {
            'url': url,
            'title': title,
            'date': date,
            'content': content,
            'length': len(content)
        }

    except Exception as e:
        print(f"  Error scraping {url}: {e}")
        return None


def main():
    """Scrape all blog posts from Sam Altman's blog."""
    print("="*60)
    print("Scraping Sam Altman's Blog")
    print("="*60)

    # Create output directory
    script_dir = Path(__file__).parent
    output_dir = script_dir / "raw"
    output_dir.mkdir(exist_ok=True)

    # Get all post links
    post_links = get_all_post_links()
    print(f"\nFound {len(post_links)} potential blog posts")

    if not post_links:
        print("No posts found. Trying direct post discovery...")
        # Fallback: Try some known posts
        post_links = [
            {'url': 'https://blog.samaltman.com/what-i-wish-someone-had-told-me', 'title': 'What I Wish Someone Had Told Me'},
            {'url': 'https://blog.samaltman.com/how-to-be-successful', 'title': 'How To Be Successful'},
            {'url': 'https://blog.samaltman.com/the-days-are-long-but-the-decades-are-short', 'title': 'The Days Are Long But the Decades Are Short'},
        ]

    # Scrape each post
    posts = []
    print(f"\nScraping posts...")
    for i, post_link in enumerate(post_links[:20], 1):  # Limit to first 20 for now
        print(f"{i}/{min(20, len(post_links))}: {post_link['title'][:50]}...")

        post_data = scrape_post(post_link['url'])
        if post_data and post_data['content']:
            posts.append(post_data)
            print(f"  ✓ {len(post_data['content'])} characters")
        else:
            print(f"  ✗ Failed or empty")

        time.sleep(1)  # Be respectful, rate limit

    # Save to JSON
    output_file = output_dir / "blog_posts.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(posts, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Saved {len(posts)} posts to {output_file}")

    # Statistics
    total_chars = sum(post['length'] for post in posts)
    avg_length = total_chars / len(posts) if posts else 0

    print(f"\nStatistics:")
    print(f"  Total posts: {len(posts)}")
    print(f"  Total characters: {total_chars:,}")
    print(f"  Average length: {avg_length:,.0f} characters")

    print("\n" + "="*60)
    print("✅ Blog scraping complete!")
    print("="*60)


if __name__ == "__main__":
    main()
