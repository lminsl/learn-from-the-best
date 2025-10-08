# Development Milestones

**MVP Goal**: Text-based chat with Marcus Aurelius, Sam Altman, and Paul Graham, powered by original sources

---

## Milestone 1: Development Environment Setup ⬜

**Goal**: Set up local development environment with all necessary tools
**Git Milestone**: Commit after setup with message "chore: initial project setup and dependencies"

### Tasks
- [ ] Install/verify Python 3.11+
- [ ] Install PostgreSQL 15+ and pgvector extension
- [ ] Install Ollama and download Llama 3 model
- [ ] Create Python virtual environment
- [ ] Install Python dependencies (FastAPI, sentence-transformers, etc.)
- [ ] Initialize Next.js project with Tailwind CSS
- [ ] Create basic project structure (folders, configs)

### Testing
- [ ] Verify Python version and virtual environment
- [ ] Test PostgreSQL connection and pgvector extension
- [ ] Test Ollama with simple prompt
- [ ] Test sentence-transformers with sample embedding
- [ ] Run Next.js dev server successfully

### Success Criteria
- All tools installed and working
- Can generate embeddings locally
- Can query Ollama locally
- Dev servers run without errors

---

## Milestone 2: Database Schema & Setup ⬜

**Goal**: Create and test database schema for storing figures, sources, and content
**Git Milestone**: Commit after schema creation with message "feat: add database schema and initialization scripts"

### Tasks
- [ ] Write SQL schema for `figures` table
- [ ] Write SQL schema for `sources` table
- [ ] Write SQL schema for `content` table
- [ ] Write SQL schema for `embeddings` table (with pgvector)
- [ ] Create database initialization script
- [ ] Add sample data for Marcus Aurelius
- [ ] Add sample data for Sam Altman

### Testing
- [ ] Run schema creation script
- [ ] Verify all tables created correctly
- [ ] Insert test data and query it back
- [ ] Test vector similarity search with sample embeddings
- [ ] Verify foreign key constraints work

### Success Criteria
- Database schema created without errors
- Can insert and query data
- Vector similarity search works
- Sample data for both figures present

---

## Milestone 3: Data Collection - Marcus Aurelius ⬜

**Goal**: Collect and store all content from "Meditations" by Marcus Aurelius
**Git Milestone**: Commit after completing all tasks with message "feat: add Marcus Aurelius data collection"

### Tasks
- [ ] Find and download public domain text of Meditations (Project Gutenberg)
- [ ] Write Python script to parse and chunk text
- [ ] Add metadata (book number, section, etc.)
- [ ] Store in database (sources + content tables)
- [ ] Generate embeddings for all chunks
- [ ] Store embeddings in database

### Testing
- [ ] Verify text is properly parsed (no encoding issues)
- [ ] Check chunk sizes are reasonable (not too large/small)
- [ ] Verify all chunks stored in database
- [ ] Test vector search with sample query
- [ ] Manually verify a few chunks match original text

### Success Criteria
- Complete Meditations text in database
- ~500-1000 content chunks (estimate)
- All embeddings generated and stored
- Vector search returns relevant passages

---

## Milestone 4: Data Collection - Sam Altman ⬜

**Goal**: Collect content from Sam Altman's blog and store in database
**Git Milestone**: Commit after completing with message "feat: add Sam Altman data collection"

### Tasks
- [ ] Write web scraper for blog.samaltman.com
- [ ] Extract all blog posts with metadata (title, date, URL)
- [ ] Chunk blog posts appropriately
- [ ] Store in database (sources + content tables)
- [ ] Generate embeddings for all chunks
- [ ] Store embeddings in database

### Testing
- [ ] Verify scraper gets all blog posts
- [ ] Check metadata is accurate (dates, URLs)
- [ ] Verify HTML to text conversion is clean
- [ ] Test vector search with sample query about Sam's views
- [ ] Manually verify a few posts match original content

### Success Criteria
- All blog posts collected and stored
- Metadata accurate and complete
- Embeddings generated and stored
- Vector search returns relevant passages

---

## Milestone 5: Data Collection - Paul Graham ⬜

**Goal**: Collect content from Paul Graham's essays and store in database
**Git Milestone**: Commit after completing with message "feat: add Paul Graham data collection"

### Tasks
- [ ] Write web scraper for paulgraham.com essays
- [ ] Extract all essays with metadata (title, date, URL)
- [ ] Download "On Lisp" book from his website
- [ ] Chunk essays appropriately
- [ ] Store in database (sources + content tables)
- [ ] Generate embeddings for all chunks
- [ ] Store embeddings in database

### Testing
- [ ] Verify scraper gets all essays (~200+)
- [ ] Check metadata is accurate (dates, URLs)
- [ ] Verify HTML to text conversion is clean
- [ ] Test vector search with sample query about Paul's views
- [ ] Manually verify a few essays match original content

### Success Criteria
- All essays collected and stored
- "On Lisp" book processed
- Metadata accurate and complete
- Embeddings generated and stored
- Vector search returns relevant passages

---

## Milestone 6: RAG Pipeline - Core Functionality ⬜

**Goal**: Build and test the core RAG (Retrieval-Augmented Generation) pipeline
**Git Milestone**: Commit after testing with message "feat: implement RAG pipeline"

### Tasks
- [ ] Write function to generate query embeddings
- [ ] Write function to search vector database (pgvector similarity)
- [ ] Write function to retrieve and rank top-k results
- [ ] Write function to format context for LLM
- [ ] Write function to call Ollama with context + query
- [ ] Write function to parse response and extract citations
- [ ] Create end-to-end RAG pipeline function

### Testing
- [ ] Test with sample query: "What is the nature of happiness?"
- [ ] Verify relevant passages retrieved for Marcus Aurelius
- [ ] Verify relevant passages retrieved for Sam Altman
- [ ] Test LLM response quality and coherence
- [ ] Verify citations point to correct sources
- [ ] Test error handling (no results, Ollama down, etc.)

### Success Criteria
- RAG pipeline works end-to-end
- Retrieves relevant source material
- LLM generates coherent responses
- Citations are accurate

---

## Milestone 7: Backend API - Core Endpoints ⬜

**Goal**: Create FastAPI backend with essential endpoints
**Git Milestone**: Commit after testing with message "feat: implement backend API endpoints"

### Tasks
- [ ] Set up FastAPI application structure
- [ ] Create `/api/figures` endpoint (list all figures)
- [ ] Create `/api/figures/{id}` endpoint (get figure details)
- [ ] Create `/api/chat` endpoint (POST, handles chat messages)
- [ ] Integrate RAG pipeline with chat endpoint
- [ ] Add request/response models (Pydantic)
- [ ] Add basic error handling
- [ ] Add CORS for frontend communication

### Testing
- [ ] Test GET /api/figures returns both figures
- [ ] Test GET /api/figures/marcus-aurelius returns details
- [ ] Test POST /api/chat with Marcus Aurelius query
- [ ] Test POST /api/chat with Sam Altman query
- [ ] Test error cases (invalid figure_id, empty message, etc.)
- [ ] Test CORS from frontend origin

### Success Criteria
- All endpoints respond correctly
- Chat endpoint returns RAG-generated responses
- Error handling works
- Can call API from frontend

---

## Milestone 8: Frontend - Basic UI ⬜

**Goal**: Create minimal working UI for chat interface
**Git Milestone**: Commit after testing with message "feat: implement frontend chat interface"

### Tasks
- [ ] Create home page with figure selection
- [ ] Create chat page layout
- [ ] Add message input component
- [ ] Add message display component (user + avatar)
- [ ] Add loading states
- [ ] Connect to backend API
- [ ] Add source citation display
- [ ] Basic styling with Tailwind

### Testing
- [ ] Navigate between home and chat pages
- [ ] Select Marcus Aurelius, send message, get response
- [ ] Select Sam Altman, send message, get response
- [ ] Verify loading states appear correctly
- [ ] Verify citations are clickable/expandable
- [ ] Test on different screen sizes (responsive)

### Success Criteria
- Can chat with both figures
- UI is clean and functional
- Citations display correctly
- Responsive design works

---

## Milestone 9: Testing & Refinement ⬜

**Goal**: Thoroughly test the MVP and fix issues
**Git Milestone**: Commit after refinements with message "refactor: improve performance and fix bugs"

### Tasks
- [ ] Test conversation flow with 10+ messages each figure
- [ ] Verify response quality and relevance
- [ ] Check citation accuracy (manual verification)
- [ ] Test edge cases (long messages, special characters, etc.)
- [ ] Optimize embedding search performance
- [ ] Optimize LLM response time
- [ ] Add loading indicators and error messages
- [ ] Write system prompts for each figure (philosophy/background, not personality)

### Testing
- [ ] Have 5+ minute conversation with each figure
- [ ] Try to "break" the chat (weird inputs, etc.)
- [ ] Verify all citations lead to correct sources
- [ ] Measure response time (should be <10s)
- [ ] Test with multiple users (if possible)

### Success Criteria
- Consistent, high-quality responses in modernized language
- Citations are 95%+ accurate
- Response time acceptable (<10s)
- No critical bugs
- System prompts capture figure philosophies/frameworks, not personalities

---

## Milestone 10: Documentation & Polish ⬜

**Goal**: Prepare MVP for public deployment
**Git Milestone**: Commit after documentation with message "docs: add README and deployment guide"

### Tasks
- [ ] Write README.md with project overview
- [ ] Document API endpoints
- [ ] Document local setup instructions
- [ ] Add environment variable configuration
- [ ] Create deployment guide
- [ ] Add basic analytics (conversation count)
- [ ] Create simple about page
- [ ] Add figure biographies to UI

### Testing
- [ ] Follow setup instructions on clean machine
- [ ] Verify all documentation is accurate
- [ ] Test deployment process

### Success Criteria
- Clear documentation for developers
- Easy to set up locally
- Ready for deployment

---

## Milestone 11: Deployment ⬜

**Goal**: Deploy MVP to public environment
**Git Milestone**: Tag release with "git tag v1.0.0-mvp" after successful deployment

### Tasks
- [ ] Set up PostgreSQL database on hosting provider
- [ ] Deploy backend to Railway/Fly.io
- [ ] Deploy frontend to Vercel
- [ ] Configure environment variables
- [ ] Set up domain (if available)
- [ ] Test production deployment
- [ ] Monitor for errors

### Testing
- [ ] Test all functionality on production
- [ ] Verify database connections work
- [ ] Test from multiple devices/browsers
- [ ] Check performance under load

### Success Criteria
- MVP accessible via public URL
- All features work in production
- No critical errors
- Performance acceptable

---

## Future Milestones (Post-MVP)

### Milestone 12: Additional Figures
- Add 3-5 more figures
- Expand data collection

### Milestone 13: Advanced Features
- Conversation history
- User accounts
- Source browsing page
- Improved citations

### Milestone 14: Voice Interface
- Text-to-speech for responses
- Voice input capability

---

## Current Status

**Active Milestone**: Milestone 1 - Development Environment Setup
**Progress**: 0/11 milestones completed
**Target MVP Completion**: 4-6 weeks

---

## Git Workflow

**Commit Frequency**: Commit at each major milestone completion (as noted above)

**Commit Message Format**: Use conventional commits
- `feat:` - New features
- `fix:` - Bug fixes
- `refactor:` - Code refactoring
- `docs:` - Documentation changes
- `chore:` - Maintenance tasks (dependencies, setup)
- `test:` - Adding or updating tests

**Additional Git Guidelines**:
- Commit small, working increments within milestones
- Don't wait until entire milestone is done - commit working pieces
- Always test before committing
- Write clear, descriptive commit messages
- Update DEVLOG.md before major commits to document rationale
