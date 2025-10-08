# Claude Development Guide

This file serves as a reference for Claude (or any AI assistant) working on this project. It contains key decisions, rationales, and guidelines for development.

---

## Project Overview

**Name**: Learn From The Best
**Purpose**: A public website enabling text-based conversations with AI avatars of historical and modern figures, trained exclusively on original source material.

**Core Principle**: All responses must be grounded in original sources (books, articles, interviews, speeches, etc.) with accurate citations.

---

## MVP Scope

### Target Figures (MVP)
1. **Marcus Aurelius** - Historical figure, Stoic philosopher, Roman Emperor
   - Primary source: "Meditations" (complete text, multiple translations)
   - Secondary sources: Ancient historical texts (Cassius Dio, Historia Augusta)
2. **Sam Altman** - Modern figure, tech entrepreneur, OpenAI CEO, YC president
   - Primary sources: Personal blog (blog.samaltman.com), Twitter/X, interviews, podcasts, HN comments
3. **Paul Graham** - Modern figure, essayist, programmer, YC founder, Lisp expert
   - Primary sources: Essays (paulgraham.com ~200+), books ("On Lisp", "Hackers & Painters"), HN comments (very active)

### MVP Features
- Text-based chat interface
- Three figures available (one historical, two modern)
- RAG-based responses with source citations
- Simple, clean UI
- Locally-hosted with deployment capability

### Explicitly Out of Scope (for MVP)
- Voice interface
- User accounts / authentication
- Conversation history persistence
- More than 3 figures
- Mobile apps
- Advanced analytics

---

## Technology Stack

### Backend
- **Python 3.11+** with **FastAPI**
  - Rationale: Superior ML/AI ecosystem, excellent for embeddings
- **PostgreSQL 15+** with **pgvector** extension
  - Rationale: Open source, handles both structured data and vector embeddings
- **sentence-transformers** (model: all-MiniLM-L6-v2)
  - Rationale: Open source, fast, runs locally, no API costs
- **Ollama** with **Llama 3** or **Mistral**
  - Rationale: Open source LLM, runs locally, no API costs, good quality

### Frontend
- **Next.js 14+** (React) with TypeScript
  - Rationale: Modern, excellent DX, built-in routing and API routes
- **Tailwind CSS**
  - Rationale: Fast prototyping, utility-first styling
- **React Context** for state management
  - Rationale: Built-in, sufficient for MVP

### Infrastructure
- **Local Development**: macOS
- **Hosting**: Vercel (frontend) + Railway/Fly.io (backend)
- **Database Hosting**: Railway/Supabase/Neon (PostgreSQL with pgvector)

### Key Libraries
```python
# Backend
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
psycopg2-binary>=2.9.9
pgvector>=0.2.3
sentence-transformers>=2.2.2
ollama>=0.1.0
pydantic>=2.5.0
python-dotenv>=1.0.0
```

```json
// Frontend
{
  "next": "^14.0.0",
  "react": "^18.2.0",
  "react-dom": "^18.2.0",
  "tailwindcss": "^3.3.0",
  "typescript": "^5.2.0"
}
```

---

## Architecture

### RAG (Retrieval-Augmented Generation) Pipeline

1. **User Query** → Chat interface
2. **Query Embedding** → Convert query to vector using sentence-transformers
3. **Vector Search** → Query pgvector for top-k similar content chunks
4. **Context Assembly** → Format retrieved passages with metadata
5. **LLM Prompt** → Send context + query + system prompt to Ollama
6. **Response Generation** → LLM generates response in figure's style
7. **Citation Extraction** → Parse and link citations to sources
8. **Display** → Show response with expandable citations in UI

### Database Schema

```sql
-- Figures (historical/modern people)
CREATE TABLE figures (
    id SERIAL PRIMARY KEY,
    slug VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    birth_date DATE,
    death_date DATE,
    era VARCHAR(50),
    bio TEXT,
    system_prompt TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Sources (books, articles, interviews, etc.)
CREATE TABLE sources (
    id SERIAL PRIMARY KEY,
    figure_id INTEGER REFERENCES figures(id),
    source_type VARCHAR(50),
    source_tier VARCHAR(20) CHECK (source_tier IN ('primary', 'secondary')),
    title TEXT NOT NULL,
    original_url TEXT,
    publication_date DATE,
    collection_date DATE DEFAULT NOW(),
    is_verified BOOLEAN DEFAULT false,
    metadata JSONB
);

-- Content (chunks of text from sources)
CREATE TABLE content (
    id SERIAL PRIMARY KEY,
    source_id INTEGER REFERENCES sources(id),
    text_content TEXT NOT NULL,
    sequence_order INTEGER,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Embeddings (vector representations)
CREATE TABLE embeddings (
    id SERIAL PRIMARY KEY,
    content_id INTEGER REFERENCES content(id),
    embedding vector(384), -- dimension for all-MiniLM-L6-v2
    model_version VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create vector similarity search index
CREATE INDEX embeddings_vector_idx ON embeddings
USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
```

### API Endpoints

```
GET  /api/figures
     → List all available figures

GET  /api/figures/{slug}
     → Get details for specific figure

POST /api/chat
     Body: { figure_id, message, conversation_id? }
     → Send message, get response with citations

GET  /api/sources/{figure_slug}
     → List all sources for a figure (future)
```

### System Prompts

Each figure has a custom system prompt that:
- Describes their background, era, and key philosophies/frameworks
- Instructs the LLM to respond from their perspective
- **Uses modernized, accessible language (no archaic speech)**
- Requires citing sources with inline footnotes [1]
- Handles cases where context doesn't contain relevant info

Example structure:
```
You are {figure_name}, {brief_bio}.

Key philosophies/frameworks in your thinking:
- {philosophy_1}
- {philosophy_2}

When responding:
1. Answer in first person as {figure_name}
2. Use modern, accessible language (not archaic or period-specific speech)
3. ALWAYS cite sources using inline footnotes [1], [2], etc.
4. If context doesn't contain relevant info, say so honestly
5. Prefer primary sources over secondary sources when both are available

Context from your works:
{retrieved_passages}

User question: {user_query}
```

**Important**: System prompts document philosophies manually, not through automated personality extraction.

---

## Development Principles

### 1. Small, Testable Components
- Build small pieces of functionality
- Test thoroughly before moving on
- Don't build large features in one go

### 2. Documentation First
- Document all decisions and rationales
- Update DEVLOG.md with all changes
- Keep MILESTONES.md current

### 3. Milestone-Driven
- Follow the milestones in MILESTONES.md
- Complete one milestone before starting next
- Mark tasks complete as you go

### 4. Testing Requirements
Each milestone has explicit testing criteria:
- Unit tests for core functions
- Integration tests for API endpoints
- Manual testing for UI/UX
- Verify all tests pass before marking milestone complete

### 5. Open Source First
- Prefer open-source alternatives
- Avoid vendor lock-in
- Use local execution where possible
- Document any paid services used

---

## Development Workflow

### Starting Work
1. Check MILESTONES.md for current milestone
2. Review tasks for that milestone
3. Check DEVLOG.md for recent changes
4. Ensure git is initialized: `git init` (if not already)
5. Start with first incomplete task

### During Development
1. Build small, testable component
2. Test thoroughly
3. **Commit working increments**: Don't wait for entire milestone
   - Example: After writing a working scraper, commit it
   - Example: After schema creation, commit it
4. Document changes in DEVLOG.md before major commits
5. Update MILESTONES.md (mark tasks complete)
6. Commit with clear, conventional commit message

### Completing Milestone
1. Verify all tasks complete
2. Run all tests in "Testing" section
3. Verify "Success Criteria" met
4. Document in DEVLOG.md
5. **Make milestone commit** with message specified in MILESTONES.md
6. Move to next milestone

---

## Git Workflow

### Initialization
```bash
# If not already initialized
git init
git add .
git commit -m "chore: initial commit with documentation"
```

### Commit Frequency
- **Within milestones**: Commit small, working increments
  - After completing a single working script
  - After a successful test passes
  - After fixing a bug
  - Every 30-60 minutes of productive work
- **Milestone completion**: Make a dedicated milestone commit (see MILESTONES.md)
- **Before major refactors**: Commit working state first

### Commit Message Format

Use **Conventional Commits** format:

```
<type>: <description>

[optional body]

[optional footer]
```

**Types:**
- `feat:` - New feature (e.g., "feat: add Marcus Aurelius data scraper")
- `fix:` - Bug fix (e.g., "fix: handle empty responses in RAG pipeline")
- `refactor:` - Code refactoring without changing functionality
- `docs:` - Documentation only (e.g., "docs: update DEVLOG with API decisions")
- `chore:` - Maintenance (e.g., "chore: add Python dependencies")
- `test:` - Adding or updating tests
- `style:` - Code style changes (formatting, etc.)
- `perf:` - Performance improvements

**Examples:**
```bash
git commit -m "feat: implement blog scraper for Sam Altman"
git commit -m "fix: correct embedding dimension for pgvector"
git commit -m "chore: add FastAPI and dependencies to requirements.txt"
git commit -m "docs: update DEVLOG with data collection strategy"
git commit -m "refactor: optimize vector search query performance"
```

### Milestone Commits

Each milestone in MILESTONES.md specifies a milestone commit message. Make this commit after completing ALL tasks and tests for that milestone.

**Example milestone commits:**
- Milestone 1: `git commit -m "chore: initial project setup and dependencies"`
- Milestone 2: `git commit -m "feat: add database schema and initialization scripts"`
- Milestone 3: `git commit -m "feat: add Marcus Aurelius data collection"`
- Milestone 11 (Deployment): `git tag v1.0.0-mvp` (after commit)

### Git Best Practices

1. **Commit often**: Small, atomic commits are better than large ones
2. **Test before committing**: Ensure code works before committing
3. **Write clear messages**: Future you will thank present you
4. **Update DEVLOG.md**: Document rationale for major changes before committing
5. **Don't commit secrets**: Never commit API keys, passwords, .env files
6. **Use .gitignore**: Exclude venv/, __pycache__/, .env, node_modules/, etc.

### Typical Development Session

```bash
# Start working on Milestone 3: Marcus Aurelius data collection
cd /Users/minjaekwon1/learn-from-the-best

# Create scraper script
# ... write code ...
python scripts/marcus_aurelius/download_meditations.py
# Test it works

# Commit the working scraper
git add scripts/marcus_aurelius/download_meditations.py
git commit -m "feat: add Meditations downloader from Project Gutenberg"

# Create parser script
# ... write code ...
python scripts/marcus_aurelius/parse_gutenberg_text.py
# Test it works

# Commit the working parser
git add scripts/marcus_aurelius/parse_gutenberg_text.py
git commit -m "feat: add text parser and chunker for Meditations"

# After completing ALL Milestone 3 tasks and tests
git add .
git commit -m "feat: add Marcus Aurelius data collection"
# ^ This is the milestone commit

# Document in DEVLOG
# Update DEVLOG.md with what was accomplished
git add DEVLOG.md
git commit -m "docs: update DEVLOG for Milestone 3 completion"
```

### When to Push to Remote

- After each milestone completion (if remote repo exists)
- Before major refactors
- At end of each development session
- When deploying

```bash
# If using GitHub/GitLab
git remote add origin <repo-url>
git push -u origin main
```

---

## Key Files

- `outline.md` - Comprehensive project architecture and plan
- `MILESTONES.md` - Detailed development milestones and progress
- `DEVLOG.md` - Chronological log of all changes and decisions
- `CLAUDE.md` - This file, AI assistant guide

---

## Important Notes

### Data Collection
- **Authenticity**: Source is authentic if we can verify it's original (published by the figure or verified firsthand)
- **Primary vs Secondary**: Use both, but mark clearly with `source_tier` field
  - Primary: Direct writings, speeches, interviews with the figure
  - Secondary: Contemporary accounts, biographical texts
  - Prefer primary but use secondary with clear marking
- **Translations**: For historical figures, use modern translations; responses always use modernized, accessible language
- **Metadata Requirements**: Include URL, date, type, tier, verification status
- **Legal Approach**: Crawl all publicly available content (no paywalled/private content)

### Response Quality
- Responses must be grounded in retrieved context
- **Citations**: Use inline footnotes [1], [2] with expandable references showing source title, date, link
- If no relevant context found, say so honestly
- Don't hallucinate information
- **Language Style**: Always use modernized, accessible language (no archaic speech for historical figures)

### Performance Targets (MVP)
- Response time: <10 seconds
- Embedding generation: <1 second per chunk
- Vector search: <500ms
- Database queries: <100ms

### Cost Management
**Target**: $0-15/month for MVP

- **LLM**: Ollama (local/free) - $0 per query
- **Embeddings**: sentence-transformers (local/free) - $0 per query
- **Vector DB**: pgvector in PostgreSQL (free)
- **Hosting**:
  - Frontend: Vercel free tier
  - Backend: Railway/Fly.io free tier (may need $5-10/month)
  - Database: Railway/Fly.io PostgreSQL (~$5/month)
- **Total estimated cost**: $0-15/month

### Security Considerations
- Sanitize all user inputs
- Use parameterized queries (prevent SQL injection)
- Rate limit API endpoints
- Validate all request data with Pydantic models

### Legal Considerations
- **Content Collection**: Only publicly available sources
- **Copyright**: Public domain for historical figures; fair use for modern (educational/non-commercial)
- **Scraping**: Follow robots.txt and terms of service
- **Takedown Policy**: Include process for living figures/estates to request removal
- **Attribution**: Always link back to original sources in citations

---

## Common Commands

### Backend Development
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload --port 8000

# Run Ollama
ollama run llama3
```

### Frontend Development
```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build
```

### Database
```bash
# Start PostgreSQL (macOS with Homebrew)
brew services start postgresql@15

# Connect to database
psql -d learn_from_the_best

# Run schema
psql -d learn_from_the_best -f schema.sql
```

---

## Current Status

**Current Milestone**: 1 - Development Environment Setup
**Last Updated**: 2025-10-07
**MVP Target**: 4-6 weeks (part-time/side project, 10-15 hours/week)

See MILESTONES.md for detailed progress tracking.

---

## Future Considerations (Post-MVP)

- Voice interface with TTS
- Conversation history with user accounts
- Multi-figure conversations (debate mode)
- Additional figures (10+)
- Fine-tuned models per figure
- Mobile applications
- API for third-party access

---

## Questions or Issues?

Update DEVLOG.md with:
- What you tried
- What worked/didn't work
- Decisions made and why
- Next steps
