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

## Setup

### Prerequisites
- Python 3.11+
- PostgreSQL 15+ with pgvector
- Node.js 18+
- Ollama with Llama 3 model

### Backend Setup

1. Create virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Set up database:
```bash
# Create database
createdb learn_from_the_best

# Run migrations (coming soon)
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run development server:
```bash
npm run dev
```

### Running the Application

1. Start PostgreSQL:
```bash
brew services start postgresql@15
```

2. Start Ollama:
```bash
brew services start ollama
```

3. Start backend (from project root):
```bash
source venv/bin/activate
uvicorn backend.app.main:app --reload --port 8000
```

4. Start frontend (in separate terminal):
```bash
cd frontend
npm run dev
```

Visit http://localhost:3000 to see the application.

## Development Status

Currently in Milestone 1: Development Environment Setup ✅

See [MILESTONES.md](MILESTONES.md) for detailed development plan.

## Documentation

- [CLAUDE.md](CLAUDE.md) - AI assistant development guide
- [DEVLOG.md](DEVLOG.md) - Development log and decisions
- [MILESTONES.md](MILESTONES.md) - Development milestones
- [outline.md](outline.md) - Comprehensive project architecture

## License

TBD
