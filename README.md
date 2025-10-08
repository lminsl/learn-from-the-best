# Learn From The Best

A public website enabling text-based conversations with AI avatars of historical and modern figures, trained exclusively on original source material.

## MVP Figures

- **Marcus Aurelius** - Stoic philosopher, Roman Emperor
- **Sam Altman** - Tech entrepreneur, OpenAI CEO, YC president
- **Paul Graham** - Essayist, programmer, YC founder

## Tech Stack

### Backend
- Python 3.11+ with FastAPI
- PostgreSQL 15+ with pgvector extension
- sentence-transformers for embeddings (all-MiniLM-L6-v2)
- Ollama with Llama 3 for LLM

### Frontend
- Next.js 14+ (React) with TypeScript
- Tailwind CSS
- React Context for state management

## Project Structure

```
learn-from-the-best/
├── backend/
│   ├── app/
│   │   ├── api/        # FastAPI endpoints
│   │   ├── models/     # Pydantic models and database schemas
│   │   ├── services/   # Business logic (RAG pipeline, embeddings, etc.)
│   │   └── utils/      # Helper functions
│   ├── scripts/        # Data collection scripts
│   │   ├── marcus_aurelius/
│   │   ├── sam_altman/
│   │   └── paul_graham/
│   └── data/           # Raw and processed data
│       ├── raw/
│       └── processed/
├── frontend/           # Next.js application
├── requirements.txt    # Python dependencies
└── .env.example        # Environment variables template
```

## Quick Start

### Prerequisites
- Python 3.11+ (tested with 3.13.7)
- PostgreSQL 15+ with pgvector extension
- Node.js 18+
- Ollama with Llama 3 model

### Installation

1. **Install system dependencies** (macOS):
```bash
# Install PostgreSQL 15
brew install postgresql@15
brew services start postgresql@15

# Install pgvector
brew install pgvector
cd /tmp && git clone https://github.com/pgvector/pgvector.git
cd pgvector && export PG_CONFIG=/opt/homebrew/opt/postgresql@15/bin/pg_config
make && make install

# Install Ollama
brew install ollama
brew services start ollama
ollama pull llama3
```

2. **Set up backend**:
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your database username (default: your macOS username)

# Initialize database and load Marcus Aurelius data
python backend/init_db.py
python backend/scripts/marcus_aurelius/download_meditations.py
python backend/scripts/marcus_aurelius/parse_meditations.py
python backend/scripts/marcus_aurelius/load_to_database.py
```

3. **Set up frontend**:
```bash
cd frontend
npm install
```

### Running the Application

**Terminal 1 - Backend API**:
```bash
source venv/bin/activate
cd backend
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend**:
```bash
cd frontend
npm run dev
```

**Access the app**: http://localhost:3000

### Testing the RAG Pipeline

Test the backend directly:
```bash
source venv/bin/activate
python backend/test_rag.py
```

## Current Features

✅ **Fully Functional MVP**:
- Chat with **Marcus Aurelius** (633 passages from Meditations)
- Chat with **Sam Altman** (118 chunks from 13 blog posts)
- Chat with **Paul Graham** (779 chunks from 24 essays)
- RAG pipeline with vector similarity search
- Proper citations with source references
- Clean, responsive UI
- Real-time chat interface
- 1,530 total content chunks embedded and searchable

⏳ **Future Enhancements**:
- Multi-turn conversation history
- Additional figures
- More data sources (Twitter, HN comments, podcasts)
- Voice interface
- Production deployment

## API Documentation

### Endpoints

**GET /api/figures**
- Returns list of all available figures

**GET /api/figures/{slug}**
- Returns details for specific figure (e.g., `marcus-aurelius`)

**POST /api/chat**
- Body: `{ "figure_slug": "marcus-aurelius", "message": "your question" }`
- Returns: Response with citations

### Example Usage

```bash
# List figures
curl http://localhost:8000/api/figures

# Chat with Marcus Aurelius
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"figure_slug": "marcus-aurelius", "message": "What is the nature of happiness?"}'
```

## Development Status

**Completed Milestones**: 10/11 (91%)
- ✅ Milestone 1: Development Environment Setup
- ✅ Milestone 2: Database Schema & Setup
- ✅ Milestone 3: Data Collection - Marcus Aurelius (633 chunks)
- ✅ Milestone 4: Data Collection - Sam Altman (118 chunks)
- ✅ Milestone 5: Data Collection - Paul Graham (779 chunks)
- ✅ Milestone 6: RAG Pipeline - Core Functionality
- ✅ Milestone 7: Backend API - Core Endpoints
- ✅ Milestone 8: Frontend UI - Basic Chat Interface
- ✅ Milestone 9: Testing & Refinement
- ✅ Milestone 10: Documentation & Polish
- ⏳ Milestone 11: Deployment (prepared, ready when needed)

See [MILESTONES.md](MILESTONES.md) for detailed development plan and [DEVLOG.md](DEVLOG.md) for complete development history.

## Documentation

- [CLAUDE.md](CLAUDE.md) - AI assistant development guide
- [DEVLOG.md](DEVLOG.md) - Development log and decisions
- [MILESTONES.md](MILESTONES.md) - Development milestones
- [outline.md](outline.md) - Comprehensive project architecture

## License

TBD
