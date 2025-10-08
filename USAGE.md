# Usage Guide

Quick guide to using Learn From The Best locally.

## Starting the Application

### Step 1: Start Services

Make sure these are running:
```bash
brew services start postgresql@15
brew services start ollama
```

### Step 2: Start Backend

```bash
# From project root
source venv/bin/activate
cd backend
uvicorn app.main:app --reload --port 8000
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Step 3: Start Frontend

In a new terminal:
```bash
# From project root
cd frontend
npm run dev
```

You should see:
```
  ▲ Next.js 15.5.4
  - Local:        http://localhost:3000

 ✓ Starting...
 ✓ Ready in 2.3s
```

### Step 4: Open Browser

Visit: http://localhost:3000

## Using the Chat Interface

1. **Home page**: You'll see cards for each available figure
2. **Select a figure**: Click on Marcus Aurelius (currently the only figure with data)
3. **Start chatting**: Type your question and press Enter or click Send
4. **View citations**: Each response includes numbered citations from original sources

## Example Questions to Ask Marcus Aurelius

- "How should I deal with difficult people?"
- "What is the nature of happiness?"
- "How can I find inner peace?"
- "What should I focus on in life?"
- "How do I handle failure?"
- "What is the meaning of virtue?"
- "How should I approach my daily duties?"

## Understanding the Response

Each response from Marcus Aurelius will:
- Be written in modern, accessible language (not archaic Latin)
- Include inline citations like [1], [2], [3]
- Show source references at the bottom
- Reference specific books and sections from Meditations

## Troubleshooting

### "Failed to load figures"
- Check if backend is running on port 8000
- Visit http://localhost:8000/api/figures in browser
- Check backend terminal for errors

### "Failed to get response"
- Check if Ollama is running: `ollama list`
- Check backend logs for errors
- Try: `ollama run llama3 "test"` to verify Ollama works

### Slow responses (>30 seconds)
- First query is slow (model loading)
- Subsequent queries should be faster (~10 seconds)
- Ollama needs time to generate thoughtful responses

### Empty response or errors
- Check database has data: `psql learn_from_the_best -c "SELECT COUNT(*) FROM embeddings;"`
- Should show 633+ embeddings
- Re-run: `python backend/scripts/marcus_aurelius/load_to_database.py`

## Testing the API Directly

### Get all figures:
```bash
curl http://localhost:8000/api/figures | python -m json.tool
```

### Chat with Marcus:
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "figure_slug": "marcus-aurelius",
    "message": "What is virtue?",
    "top_k": 3
  }' | python -m json.tool
```

## Adding More Figures

To add Sam Altman or Paul Graham:

1. Create data collection scripts in `backend/scripts/{figure_name}/`
2. Download their writings (blogs, essays, etc.)
3. Parse and chunk the content
4. Load into database with embeddings
5. Update system prompts in `backend/sample_data.sql`
6. Re-run `python backend/init_db.py` (or update figures table directly)

See `backend/scripts/marcus_aurelius/` for reference implementation.

## Performance Notes

- **First query**: 15-20 seconds (model loading)
- **Subsequent queries**: 8-12 seconds
- **Embedding generation**: ~2 seconds per chunk
- **Vector search**: <500ms
- **Database queries**: <100ms

## Next Steps

1. Add data for Sam Altman and Paul Graham
2. Implement conversation history
3. Add more figures
4. Deploy to production

See [DEPLOYMENT.md](DEPLOYMENT.md) for deployment instructions.
