-- Learn From The Best - Database Schema
-- PostgreSQL 15+ with pgvector extension

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Figures table (historical and modern people)
CREATE TABLE IF NOT EXISTS figures (
    id SERIAL PRIMARY KEY,
    slug VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    birth_date DATE,
    death_date DATE,
    era VARCHAR(50) NOT NULL CHECK (era IN ('historical', 'modern')),
    bio TEXT,
    system_prompt TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Create index on slug for faster lookups
CREATE INDEX IF NOT EXISTS idx_figures_slug ON figures(slug);

-- Sources table (books, articles, interviews, etc.)
CREATE TABLE IF NOT EXISTS sources (
    id SERIAL PRIMARY KEY,
    figure_id INTEGER NOT NULL REFERENCES figures(id) ON DELETE CASCADE,
    source_type VARCHAR(50) NOT NULL,
    source_tier VARCHAR(20) NOT NULL CHECK (source_tier IN ('primary', 'secondary', 'tertiary')),
    title TEXT NOT NULL,
    original_url TEXT,
    publication_date DATE,
    collection_date DATE DEFAULT NOW(),
    is_verified BOOLEAN DEFAULT false,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create indexes for efficient queries
CREATE INDEX IF NOT EXISTS idx_sources_figure_id ON sources(figure_id);
CREATE INDEX IF NOT EXISTS idx_sources_source_type ON sources(source_type);
CREATE INDEX IF NOT EXISTS idx_sources_source_tier ON sources(source_tier);

-- Content table (chunks of text from sources)
CREATE TABLE IF NOT EXISTS content (
    id SERIAL PRIMARY KEY,
    source_id INTEGER NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
    text_content TEXT NOT NULL,
    sequence_order INTEGER,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create indexes for efficient queries
CREATE INDEX IF NOT EXISTS idx_content_source_id ON content(source_id);
CREATE INDEX IF NOT EXISTS idx_content_sequence_order ON content(source_id, sequence_order);

-- Embeddings table (vector representations with pgvector)
CREATE TABLE IF NOT EXISTS embeddings (
    id SERIAL PRIMARY KEY,
    content_id INTEGER NOT NULL REFERENCES content(id) ON DELETE CASCADE,
    embedding vector(384),  -- dimension for all-MiniLM-L6-v2
    model_version VARCHAR(100) NOT NULL DEFAULT 'all-MiniLM-L6-v2',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create unique index to prevent duplicate embeddings
CREATE UNIQUE INDEX IF NOT EXISTS idx_embeddings_content_id ON embeddings(content_id);

-- Create HNSW index for fast vector similarity search
-- Using cosine distance as the metric (most common for sentence embeddings)
CREATE INDEX IF NOT EXISTS embeddings_vector_idx ON embeddings
USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

-- Alternative: IVFFlat index (comment out HNSW above and uncomment below if needed)
-- CREATE INDEX IF NOT EXISTS embeddings_vector_idx ON embeddings
-- USING ivfflat (embedding vector_cosine_ops)
-- WITH (lists = 100);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to automatically update updated_at on figures table
CREATE TRIGGER update_figures_updated_at
    BEFORE UPDATE ON figures
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Comments for documentation
COMMENT ON TABLE figures IS 'Historical and modern figures whose works are collected';
COMMENT ON TABLE sources IS 'Original sources (books, articles, interviews, etc.) for each figure';
COMMENT ON TABLE content IS 'Chunked text content from sources';
COMMENT ON TABLE embeddings IS 'Vector embeddings for semantic search';
COMMENT ON COLUMN embeddings.embedding IS 'Vector embedding with 384 dimensions (all-MiniLM-L6-v2)';
