# RAG System - Simplified On-Demand Processing

## Overview of Changes

This update restructures the RAG system to match your requirements:

### 🔄 **What Changed**

#### **Before (Vector-Based Approach):**
1. Upload ZIP → Extract → Parse all documents → Generate embeddings → Store chunks with vectors
2. Search used vector similarity matching
3. Summaries operated on pre-processed chunks

#### **After (On-Demand Processing):**
1. Upload ZIP → Extract → Store whole documents (no preprocessing)
2. Parse, search, and summarize happen on-demand when accessing documents/pages
3. AI processing occurs in real-time when users interact with content

### 🏗️ **New Architecture**

#### **Database Schema Changes:**
- **`documents`** - Stores document metadata (unchanged)
- **`document_files`** - Stores raw document content without preprocessing
- **`ai_cache`** - Caches AI results for performance optimization
- **Removed:** `doc_chunks` table and vector functions

#### **Backend Changes:**
- **New Files:**
  - `app/routers/upload_simplified.py` - Stores whole documents
  - `app/routers/search_simplified.py` - On-demand AI search
  - `app/routers/summarize_simplified.py` - On-demand AI summarization
  - `app/routers/documents.py` - Document listing and retrieval
  - `app/services/ai_ondemand.py` - Real-time AI processing
  - `app/db/supabase_client_simplified.py` - Simplified database operations
  - `app/main_simplified.py` - Updated main application

#### **Frontend Changes:**
- Updated `api.ts` with new endpoint interfaces
- Modified `App.tsx` to use `file_id` instead of `chunk_id`
- All existing components remain functional with minimal changes

### 🚀 **How to Deploy**

#### **Step 1: Update Database Schema**
```sql
-- Run this in your Supabase SQL editor
-- File: backend/sql/schema_simplified.sql
```

#### **Step 2: Switch Backend to Simplified Version**
```bash
# In backend directory
cd backend

# Backup current main.py
mv app/main.py app/main_original.py

# Use simplified version
cp app/main_simplified.py app/main.py

# Update imports in existing files to use simplified clients
```

#### **Step 3: Update Environment**
No changes needed to environment variables - same OpenAI and Supabase setup.

#### **Step 4: Test the Changes**
```bash
# Start backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Start frontend (in frontend directory)
npm run dev
```

### 📊 **Key Benefits**

1. **Faster Uploads** - No upfront processing or embedding generation
2. **Storage Efficiency** - No duplicate data in chunks table
3. **Flexible Processing** - AI analysis happens when needed with latest models
4. **Better Caching** - Intelligent caching of AI results
5. **Easier Maintenance** - Simpler data model and processing flow

### 🔧 **API Changes**

#### **New Endpoints:**
- `GET /documents` - List all uploaded documents
- `GET /documents/{doc_id}` - Get specific document details
- `GET /page/{file_id}` - Get page content
- `GET /summarize-document/{doc_id}` - Summarize entire document

#### **Updated Endpoints:**
- `POST /upload-zip` - Now stores raw files instead of processing them
- `POST /search` - Uses `selected_file_id` instead of `selected_chunk_id`
- `GET /summarize-page/{file_id}` - Uses file_id instead of chunk_id

#### **Legacy Compatibility:**
- Old endpoints redirect to new ones where possible
- `chunk_id` parameters map to `file_id` for backward compatibility

### 💡 **Usage Flow**

1. **Upload:** User uploads ZIP → System stores raw files
2. **Browse:** User navigates folders → System shows stored structure
3. **View Page:** User clicks page → System retrieves raw content on-demand
4. **Search:** User searches → AI analyzes content in real-time
5. **Summarize:** User requests summary → AI generates summary on-demand

### 🎯 **Performance Optimizations**

- **AI Caching:** Results cached with configurable expiration
- **Smart Batching:** Multiple requests batched when possible
- **Content Limits:** Large documents processed in chunks
- **Error Handling:** Graceful fallbacks for AI failures

### 🔄 **Migration Notes**

- Existing data in `doc_chunks` table can be safely removed after migration
- Document metadata in `documents` table remains unchanged
- Upload format stays the same - ZIP files with folder structure
- Frontend components mostly unchanged - just ID field updates

This restructuring provides the flexible, on-demand processing you requested while maintaining performance through intelligent caching and error handling.