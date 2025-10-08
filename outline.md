# Learn From The Best - Project Outline

## Project Overview
A public website enabling text-based conversations with AI avatars of historical and modern figures, trained exclusively on original source material.

**Core Principle**: All data must be from original sources (writings, speeches, interviews, podcasts, etc.)

---

## Target Figures

### MVP Figures
- **Marcus Aurelius** (Historical - Stoic philosopher, Roman Emperor)
- **Sam Altman** (Modern - Tech entrepreneur, OpenAI CEO, YC president)
- **Paul Graham** (Modern - Essayist, programmer, YC founder, Lisp expert)

### Future Figures

#### Historical
- Aristotle (philosophical works)
- Shakespeare (plays, sonnets, letters)
- Seneca (Stoic writings)

#### Modern
- Elon Musk (tweets, interviews, letters, presentations)
- Ray Dalio (Principles, writings, interviews)
- Naval Ravikant (tweets, podcasts, writings)

---

## System Architecture

### 1. Data Collection System

#### Components
- **Web Scrapers**: For blog posts, articles, public writings
- **Transcript Extractors**: For podcasts, video interviews, speeches
- **Document Processors**: For books, PDFs, historical texts
- **API Integrations**: For social media posts (Twitter/X, etc.)

#### Metadata Requirements
- Original source URL/reference
- Collection timestamp
- Content type (text, transcript, book, article, tweet, etc.)
- Publication date (if available)
- Authenticity verification flag
- Source tier (primary/secondary)

#### Data Quality Standards
- **Authenticity Verification**: Source is authentic if we can verify it's original (published by the figure or verified firsthand accounts)
- **Secondary Sources**: Use them but mark clearly as secondary; include in responses but with lower confidence
- **Translations**: For historical figures, use modern translations and modernized language in responses for accessibility
- Maintain chronological information
- Flag secondary vs primary sources clearly in metadata

---

### 2. Database Design

#### Core Tables

**Figures**
- id
- name
- birth_date
- death_date (nullable)
- era (historical/modern)
- bio
- primary_language

**Sources**
- id
- figure_id
- source_type (book, interview, article, tweet, speech, etc.)
- source_tier (primary/secondary)
- title
- original_url
- publication_date
- collection_date
- is_verified (boolean - verified as authentic/original)
- language

**Content**
- id
- source_id
- text_content
- sequence_order (for books/long-form)
- metadata (JSON: timestamps, context, etc.)

**Embeddings**
- id
- content_id
- embedding_vector (vector database)
- model_version

---

### 3. AI/ML System (RAG Architecture)

#### Retrieval-Augmented Generation (RAG) Approach

**Why RAG?**
- Grounds responses in actual source material
- Enables citation of original sources
- Avoids hallucination by referencing real content
- Allows continuous updates without retraining

**Components**

1. **Embedding Generation**
   - Convert all source content to embeddings
   - Use modern embedding models (e.g., OpenAI text-embedding-3, Cohere)
   - Store in vector database (Pinecone, Weaviate, or pgvector)

2. **Retrieval System**
   - Given user query, generate query embedding
   - Search vector DB for semantically similar content
   - Rank by relevance + recency (for modern figures)
   - Filter by figure_id

3. **Context Assembly**
   - Retrieve top-k relevant passages
   - Include metadata (source, date, context)
   - Format for LLM consumption

4. **Response Generation**
   - Use LLM (Ollama/Llama 3) with system prompt
   - System prompt includes:
     - Figure's background/philosophy
     - Instruction to answer in their perspective but with modern language
     - **Strict requirement to cite sources with each claim**
   - Pass retrieved context + user query
   - Generate response with inline citations
   - **Citation Format**: Inline footnotes [1] with expandable references showing source title, date, and link

#### Per-Figure Customization
- Custom system prompts for each figure
- **Response Style**: All figures use modernized, accessible language (no archaic speech for historical figures)
- Known philosophies/frameworks manually documented per figure (e.g., Stoicism for Marcus Aurelius)
- No automated personality extraction - keep it simple with manual bio/context

---

### 4. Backend Architecture

#### Tech Stack (Decided)
- **Language**: Python 3.11+ with FastAPI
  - *Rationale*: Better ecosystem for ML/AI work, excellent libraries for embeddings and text processing
- **Database**: PostgreSQL 15+ with pgvector extension
  - *Rationale*: Open source, reliable, pgvector allows vector storage without separate service
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2 or similar)
  - *Rationale*: Open source, runs locally, no API costs, fast inference
- **LLM**: Ollama with Llama 3 or Mistral
  - *Rationale*: Open source, runs locally, no API costs, good quality responses
- **Caching**: Redis (optional for v1)
  - *Rationale*: May not need for MVP, can add later

#### API Endpoints
```
POST /api/chat
  - figure_id
  - message
  - conversation_id (optional)

GET /api/figures
  - List all available figures

GET /api/figures/{id}
  - Get figure details + available sources

GET /api/sources/{figure_id}
  - List all sources for a figure

POST /api/feedback
  - Allow users to report issues with responses
```

#### Processing Pipeline
1. User sends message
2. Retrieve conversation history (if exists)
3. Generate embedding for user query
4. Query vector DB for relevant content (filtered by figure)
5. Assemble context with sources
6. Call LLM with system prompt + context + query
7. Parse response and extract citations
8. Return response with source references
9. Store in conversation history

---

### 5. Frontend Architecture

#### Tech Stack (Decided)
- **Framework**: Next.js 14+ (React)
  - *Rationale*: Excellent DX, built-in API routes, good deployment options, large community
- **Styling**: Tailwind CSS
  - *Rationale*: Fast prototyping, utility-first, modern, minimal CSS
- **State Management**: React Context (start simple)
  - *Rationale*: Built-in, sufficient for MVP, can upgrade to Zustand later if needed
- **Hosting**: Vercel (frontend) + Railway/Fly.io (backend)
  - *Rationale*: Free tiers available, easy deployment, good for MVP

#### Pages/Routes
```
/ - Home page (grid of available figures)
/figure/{slug} - Chat interface with specific figure
/about - About the project
/sources/{figure_slug} - Browse original sources for a figure
```

#### UI Components

**Home Page**
- Grid/list of figure cards with portraits
- Filter by era (historical/modern)
- Search functionality
- Brief bio on hover/click

**Chat Interface**
- Clean chat UI (messages from user and avatar)
- Avatar persona indicator (name, image, dates)
- Source citations as expandable footnotes
- "View original source" links
- Clear conversation button
- Conversation history (if logged in)

**Source Browser**
- Timeline view of sources
- Filter by type (book, interview, etc.)
- Read full original content
- See what's been used in responses

---

### 6. Data Collection Implementation Plan

#### Phase 1: Manual Collection
- Start with most accessible sources
- Historical figures: Project Gutenberg, public domain texts
- Modern figures: Personal blogs, YouTube transcripts

#### Phase 2: Semi-Automated
- Build scrapers for consistent formats
- Sam Altman blog scraper
- YouTube transcript extractor
- Twitter/X API for public posts

#### Phase 3: Automated Pipeline
- Scheduled jobs to check for new content
- Notification system for manual review
- Quality assurance workflow

#### Data Sources by Figure

### Marcus Aurelius (Historical - Primary Sources)

**1. Meditations (Complete Text)**
- **Source**: Project Gutenberg, Internet Archive, Wikisource
- **Method**: Direct download of plain text files
- **Priority**: HIGHEST - This is the primary work
- **Translations to include**:
  - George Long translation (most common)
  - Gregory Hays translation (modern, accessible)
  - Multiple translations for better coverage
- **Chunking**: By book and section (e.g., "Book 2, Section 1")

**2. Ancient Historical Texts About Marcus**
- **Source**: Cassius Dio's Roman History (Books 71-72)
- **Source**: Historia Augusta - Life of Marcus Aurelius
- **Method**: Project Gutenberg, Internet Archive
- **Priority**: MEDIUM - Secondary sources but contemporary
- **Tier**: Mark as secondary sources

**3. Letters (if available)**
- **Source**: Correspondence with tutors (Fronto)
- **Method**: Academic databases, public domain collections
- **Priority**: MEDIUM - Primary source but less available

**4. Modern Scholarly Works (for context only)**
- **Source**: Academic papers on Stoicism and Marcus
- **Method**: Google Scholar, JSTOR (public domain only)
- **Priority**: LOW - Use sparingly, mark as tertiary sources

### Sam Altman (Modern - Primary Sources)

**1. Personal Blog (blog.samaltman.com)**
- **Method**: Web scraper using BeautifulSoup/Scrapy
- **Data collected**:
  - All blog post text
  - Publication dates
  - Post titles
  - URLs for citations
- **Priority**: HIGHEST - Direct writings
- **Technical notes**:
  - Respect robots.txt
  - Parse HTML cleanly (remove nav, ads, etc.)
  - Handle markdown/formatting
- **Frequency**: Check monthly for new posts

**2. Twitter/X Posts**
- **Method**:
  - Option A: Official X API (requires API key)
  - Option B: Nitter instances (public, no auth)
  - Option C: Manual scraping (last resort)
- **Data collected**:
  - All public tweets
  - Thread context
  - Timestamps
  - Engagement metrics (optional)
- **Priority**: HIGH - Frequent, authentic thoughts
- **Technical notes**:
  - Handle threads (link tweets together)
  - Filter out retweets vs original content
  - Store tweet IDs for verification
- **Frequency**: Daily/weekly updates

**3. Y Combinator Essays & Advice**
- **Method**: Web scraper for YC blog
- **URLs**:
  - ycombinator.com/blog (if he authored posts)
  - Old essays on paulgraham.com mentioning Sam
  - YC startup school content
- **Priority**: HIGH - Professional insights
- **Data collected**:
  - Full essay text
  - Publication dates
  - Co-authors (if any)

**4. Podcast Appearances (Audio → Transcript)**
- **Method**:
  - YouTube transcript API for video podcasts
  - Whisper (OpenAI) for audio-only (self-hosted)
  - Podcast transcript services (free tier)
- **Target podcasts**:
  - Lex Fridman podcast
  - All-In Podcast
  - 20VC (20 Minute VC)
  - The Tim Ferriss Show
  - Other tech podcasts
- **Priority**: HIGH - In-depth conversations
- **Data collected**:
  - Full transcript
  - Podcast name and episode number
  - Date recorded
  - YouTube/podcast link
  - Timestamps for key topics
- **Technical notes**:
  - Verify Sam is actually speaking (not just mentioned)
  - Clean up transcript errors
  - Note interviewer questions for context

**5. Conference Talks & Presentations**
- **Method**: YouTube transcript extraction
- **Sources**:
  - TechCrunch Disrupt talks
  - Y Combinator Startup School
  - Stanford lectures
  - Other tech conferences
- **Priority**: MEDIUM-HIGH - Prepared thoughts
- **Data collected**:
  - Full transcript
  - Event name and date
  - Slides (if available)
  - Video link

**6. Interviews (Text & Video)**
- **Method**:
  - Direct scraping for text interviews
  - YouTube transcripts for video
- **Sources**:
  - TechCrunch interviews
  - The Information
  - Bloomberg
  - Other tech media
- **Priority**: HIGH
- **Data collected**:
  - Q&A format preserved
  - Publication/interview date
  - Interviewer name
  - Source URL

**7. Reddit AMAs (Ask Me Anything)**
- **Method**: Reddit API or PRAW (Python Reddit API Wrapper)
- **Sources**:
  - r/IAmA
  - r/startups
  - Other verified AMAs
- **Priority**: MEDIUM - Direct Q&A
- **Data collected**:
  - Questions and Sam's answers
  - Date and context
  - Reddit thread link
- **Technical notes**:
  - Verify account authenticity (u/sama usually)
  - Include parent question with each answer

**8. HackerNews Comments**
- **Method**: HN API (Algolia HN Search API)
- **Username**: sama (verified account)
- **Priority**: MEDIUM - Casual but authentic thoughts
- **Data collected**:
  - All comments by sama
  - Parent context (what he's responding to)
  - Timestamps
  - Thread links
- **Technical notes**:
  - Verify username (HN shows account age/karma)
  - Include parent comment for context

**9. Public Memos & Documents**
- **Method**: Manual collection + web search
- **Sources**:
  - OpenAI blog posts (if authored by Sam)
  - Shareholder letters (if public)
  - Company announcements
  - Medium posts
- **Priority**: HIGH - Official positions
- **Data collected**:
  - Full document text
  - Publication date
  - Context/audience

**10. Books (if any)**
- **Method**: Manual transcription or OCR
- **Status**: Check if Sam has published any books
- **Priority**: HIGHEST if available

### Paul Graham (Modern - Primary Sources)

**1. Essays (paulgraham.com)**
- **Method**: Web scraper using BeautifulSoup/Scrapy
- **Data collected**:
  - All essays from 1990s to present
  - Publication dates
  - Essay titles
  - URLs for citations
  - HTML → clean text conversion
- **Priority**: HIGHEST - His definitive work, extensive collection (~200+ essays)
- **Technical notes**:
  - Simple HTML structure, easy to scrape
  - Respect robots.txt
  - Essays organized chronologically
  - Some essays have revisions/updates (track versions)
- **Frequency**: Check monthly for new essays

**2. Books**
- **Sources**:
  - "Hackers & Painters: Big Ideas from the Computer Age" (2004)
  - "On Lisp" (1993) - Available free on paulgraham.com
  - "ANSI Common Lisp" (1995)
- **Method**:
  - "On Lisp": Direct download from his website (PDF/HTML)
  - Other books: Manual transcription or purchase + OCR
- **Priority**: HIGHEST - Comprehensive, structured thoughts
- **Data collected**:
  - Full book text
  - Chapter structure
  - Publication dates
- **Technical notes**:
  - Chunk by chapter and section
  - Maintain book structure for context

**3. Twitter/X Posts**
- **Method**:
  - Official X API (requires API key)
  - Nitter instances (public, no auth)
  - Manual scraping (last resort)
- **Username**: @paulg
- **Data collected**:
  - All public tweets
  - Thread context
  - Timestamps
- **Priority**: MEDIUM-HIGH - Shorter thoughts, current views
- **Technical notes**:
  - PG tweets less frequently than Sam
  - Often shares links to his essays
  - Handle threads properly
- **Frequency**: Weekly updates

**4. Interviews (Text & Video)**
- **Method**:
  - Web scraping for text interviews
  - YouTube transcripts for video
- **Sources**:
  - Founder's Podcast (multiple episodes)
  - TechCrunch interviews
  - Stanford talks
  - Various tech media (Wired, The Atlantic, etc.)
- **Priority**: HIGH - Expansive Q&A format
- **Data collected**:
  - Full interview transcript
  - Interviewer and publication
  - Date
  - Source URL
- **Technical notes**:
  - Preserve Q&A structure
  - Many older interviews (2000s-2010s) provide historical context

**5. Podcast Appearances**
- **Method**:
  - YouTube transcript API
  - Whisper for audio-only
- **Target podcasts**:
  - Conversations with Tyler (Tyler Cowen)
  - The Knowledge Project
  - Acquired Podcast
  - Others
- **Priority**: MEDIUM-HIGH - Deep dives into thinking
- **Data collected**:
  - Full transcript
  - Podcast name and date
  - Episode link
- **Technical notes**:
  - Longer-form content
  - Often covers startup/tech philosophy

**6. HackerNews Comments**
- **Method**: HN API (Algolia HN Search API)
- **Username**: pg (founder account)
- **Priority**: HIGH - Very active on HN, authentic casual thoughts
- **Data collected**:
  - All comments by pg
  - Parent context
  - Timestamps
  - Thread links
- **Technical notes**:
  - PG is extremely active on HN
  - Often answers questions about his essays
  - Include parent comment for context
  - Valuable for clarifications and expanded thoughts

**7. Conference Talks & Lectures**
- **Method**: YouTube transcript extraction
- **Sources**:
  - Y Combinator events
  - Stanford CS lectures (guest lectures)
  - Startup School talks
  - Various tech conferences
- **Priority**: MEDIUM - Prepared presentations
- **Data collected**:
  - Full transcript
  - Event name and date
  - Video link
  - Slides (if available)

**8. Academic Papers**
- **Sources**:
  - Viaweb/Yahoo Store technical papers
  - Arc language documentation
  - Bel language specification
  - Any CS papers from grad school
- **Method**: Direct download, web scraping
- **Priority**: LOW-MEDIUM - Technical but relevant
- **Data collected**:
  - Full paper text
  - Publication venue and date
  - Co-authors if any

**9. Articles in Publications**
- **Sources**:
  - Articles he wrote for magazines/newspapers
  - Forbes, BusinessWeek contributions (if any)
  - Guest posts on other blogs
- **Method**: Web scraping, manual collection
- **Priority**: MEDIUM - Official publications
- **Data collected**:
  - Full article text
  - Publication name and date
  - URL

**10. Reddit AMAs**
- **Method**: Reddit API or PRAW
- **Sources**: r/IAmA, r/startups (if any)
- **Priority**: MEDIUM if available
- **Data collected**:
  - Questions and PG's answers
  - Date and context
  - Thread link

**11. Email Lists / Newsletters (if public archives exist)**
- **Sources**: Any public mailing lists he participated in
- **Method**: Archive scraping (if available)
- **Priority**: LOW - Difficult to verify authenticity
- **Technical notes**: Only use if clearly authentic

### Data Collection Tools & Scripts

**For Marcus Aurelius:**
```python
# Example structure
scripts/
  ├── marcus_aurelius/
  │   ├── download_meditations.py      # Project Gutenberg downloader
  │   ├── parse_gutenberg_text.py     # Text parser and chunker
  │   ├── download_historia_augusta.py # Secondary sources
  │   └── metadata.json                # Source inventory
```

**For Sam Altman:**
```python
scripts/
  ├── sam_altman/
  │   ├── scrape_blog.py              # Blog scraper
  │   ├── scrape_twitter.py           # Twitter/X scraper
  │   ├── extract_youtube_transcripts.py  # YouTube API client
  │   ├── scrape_hackernews.py        # HN API client
  │   ├── scrape_reddit_ama.py        # Reddit API client
  │   ├── collect_interviews.py       # Interview aggregator
  │   └── metadata.json                # Source inventory with URLs
```

**For Paul Graham:**
```python
scripts/
  ├── paul_graham/
  │   ├── scrape_essays.py            # paulgraham.com scraper
  │   ├── download_books.py           # Book downloader (On Lisp, etc.)
  │   ├── scrape_twitter.py           # Twitter/X scraper (@paulg)
  │   ├── scrape_hackernews.py        # HN API client (pg account - HIGH volume)
  │   ├── extract_youtube_transcripts.py  # Podcast/talk transcripts
  │   ├── collect_interviews.py       # Interview aggregator
  │   ├── scrape_reddit_ama.py        # Reddit API client (if AMAs exist)
  │   └── metadata.json                # Source inventory with URLs
```

### General Collection Pattern

**For each figure:**
1. **Create source inventory** (list all sources with URLs)
2. **Prioritize by authenticity/importance** (primary → secondary → tertiary)
3. **Build/adapt scrapers** for each source type
4. **Collect and verify** data (spot-check for accuracy)
5. **Process and chunk** appropriately (by section, paragraph, or thought)
6. **Generate embeddings** using sentence-transformers
7. **Store with metadata** (source, date, type, tier, URL)
8. **Schedule updates** for living figures (weekly/monthly)

### Data Quality Assurance

- **Deduplication**: Check for duplicate content across sources
- **Verification**: Manually verify 5-10% of collected content
- **Consistency**: Ensure all metadata fields populated
- **Completeness**: Track coverage (e.g., "90% of blog posts collected")
- **Update log**: Track when each source was last updated

---

## Implementation Phases

**Note**: Timeline estimates assume part-time/side project work (10-15 hours/week)

### Phase 1: MVP (Weeks 1-4)
- [ ] Set up database schema
- [ ] Implement basic RAG pipeline
- [ ] Collect data for 2-3 figures
- [ ] Build simple chat interface
- [ ] Deploy basic version

### Phase 2: Expansion (Weeks 5-8)
- [ ] Add 5+ more figures
- [ ] Improve UI/UX
- [ ] Add source browsing feature
- [ ] Implement conversation history
- [ ] Add feedback mechanism

### Phase 3: Enhancement (Weeks 9-12)
- [ ] Automated data collection pipelines
- [ ] Advanced RAG (re-ranking, hybrid search)
- [ ] User accounts and saved conversations
- [ ] Mobile responsive design
- [ ] Analytics and monitoring

### Phase 4: Scale (Weeks 13+)
- [ ] Voice interface (text-to-speech of responses)
- [ ] 20+ figures
- [ ] Community features
- [ ] API access for developers
- [ ] Premium features

---

## Technical Considerations

### Data Privacy & Legal
**Approach**: Crawl all publicly available content
- Only use publicly available sources (no paywalled or private content)
- Historical figures: Public domain works
- Modern figures: Publicly accessible content (blogs, social media, interviews, podcasts)
- Follow robots.txt and terms of service for scraping
- Educational/non-commercial use case strengthens fair use argument
- Store only what's needed; link back to original sources
- Include takedown policy if requested by living figures or estates

### Quality Control
- Source verification workflow
- Response quality monitoring
- User feedback loop
- Regular audits of citations

### Scalability
- Vector database performance optimization
- Caching strategy for popular queries
- CDN for static assets
- Rate limiting on API

### Cost Management
**Target**: Minimize costs as much as possible, ideally near-zero for MVP

- **LLM**: Using Ollama (local/free) - $0 per query
- **Embeddings**: Using sentence-transformers (local/free) - $0 per query
- **Vector DB**: pgvector extension in PostgreSQL (free)
- **Hosting**:
  - Frontend: Vercel free tier
  - Backend: Railway/Fly.io free tier (may need $5-10/month for decent specs)
- **Database**: Railway/Fly.io PostgreSQL free tier or cheap plan (~$5/month)
- **Total MVP cost estimate**: $0-15/month

---

## Success Metrics
- Number of conversations
- User satisfaction (feedback ratings)
- Citation accuracy rate
- Response relevance scores
- Number of figures available
- Size of source database

---

## Future Enhancements
- Voice chat with voice cloning
- Multi-figure conversations (debate mode)
- Educational curriculum integration
- Mobile apps
- API for third-party integrations
- Fine-tuned models per figure (beyond RAG)
