-- RAG Document Intelligence System Database Schema - Simplified Version
-- This schema stores whole documents and processes them on-demand

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Documents table - stores metadata about uploaded documents
CREATE TABLE IF NOT EXISTS documents (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    name TEXT NOT NULL,
    file_count INTEGER NOT NULL DEFAULT 0,
    page_count INTEGER NOT NULL DEFAULT 0,
    meta JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Document files table - stores raw document content without preprocessing
CREATE TABLE IF NOT EXISTS document_files (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    doc_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    source_path TEXT NOT NULL, -- path within the original ZIP
    page_number INTEGER NOT NULL DEFAULT 1,
    title TEXT,
    content JSONB NOT NULL, -- {text: string, raw_content: string, file_type: string, metadata: object}
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Optional: Cache table for AI-generated summaries and search results
CREATE TABLE IF NOT EXISTS ai_cache (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    cache_key TEXT UNIQUE NOT NULL, -- hash of input parameters
    cache_type TEXT NOT NULL, -- 'summary', 'search', 'parse'
    input_hash TEXT NOT NULL, -- hash of input content
    result JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_document_files_doc_id ON document_files(doc_id);
CREATE INDEX IF NOT EXISTS idx_document_files_source_path ON document_files(source_path);
CREATE INDEX IF NOT EXISTS idx_document_files_page_number ON document_files(page_number);
CREATE INDEX IF NOT EXISTS idx_ai_cache_key ON ai_cache(cache_key);
CREATE INDEX IF NOT EXISTS idx_ai_cache_type ON ai_cache(cache_type);
CREATE INDEX IF NOT EXISTS idx_ai_cache_expires ON ai_cache(expires_at);

-- Function to update document timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create triggers to automatically update timestamps
DROP TRIGGER IF EXISTS update_documents_updated_at ON documents;
CREATE TRIGGER update_documents_updated_at 
    BEFORE UPDATE ON documents 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Function to clean expired cache entries
CREATE OR REPLACE FUNCTION clean_expired_cache()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM ai_cache WHERE expires_at IS NOT NULL AND expires_at < NOW();
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Create RLS (Row Level Security) policies if needed
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE document_files ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_cache ENABLE ROW LEVEL SECURITY;

-- Allow all operations for service role (adjust as needed)
DROP POLICY IF EXISTS "Allow all for service role" ON documents;
CREATE POLICY "Allow all for service role" ON documents 
FOR ALL USING (auth.role() = 'service_role');

DROP POLICY IF EXISTS "Allow all for service role" ON document_files;
CREATE POLICY "Allow all for service role" ON document_files 
FOR ALL USING (auth.role() = 'service_role');

DROP POLICY IF EXISTS "Allow all for service role" ON ai_cache;
CREATE POLICY "Allow all for service role" ON ai_cache 
FOR ALL USING (auth.role() = 'service_role');

-- Grant necessary permissions
GRANT USAGE ON SCHEMA public TO anon, authenticated, service_role;
GRANT ALL ON ALL TABLES IN SCHEMA public TO anon, authenticated, service_role;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated, service_role;
GRANT ALL ON ALL FUNCTIONS IN SCHEMA public TO anon, authenticated, service_role;

-- Success message
DO $$
BEGIN
    RAISE NOTICE 'RAG Database Schema (Simplified) created successfully!';
    RAISE NOTICE 'Tables created: documents, document_files, ai_cache';
    RAISE NOTICE 'Vector processing removed - content processed on-demand';
    RAISE NOTICE 'Ready for document storage and on-demand processing';
END $$;
