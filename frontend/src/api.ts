import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000, // 5 minutes timeout for all requests
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface UploadResponse {
  doc_id: string;
  file_count: number;
  page_count: number;
  pages_index: Array<{
    file_id: string;
    source_path: string;
    page_number: number;
    title: string;
  }>;
}

export interface Document {
  id: string;
  name: string;
  file_count: number;
  page_count: number;
  created_at: string;
  pages: Array<{
    source_path: string;
    page_number: number;
    title: string;
  }>;
}

export interface DocumentResponse {
  id: string;
  name: string;
  file_count: number;
  page_count: number;
  created_at: string;
  meta: Record<string, any>;
  pages: Array<{
    id: string;
    source_path: string;
    page_number: number;
    title: string;
    content: Record<string, any>;
  }>;
}

export interface DocumentListResponse {
  documents: Document[];
}

export interface PageContentResponse {
  file_id: string;
  doc_id: string;
  source_path: string;
  page_number: number;
  title: string;
  content: string;
  file_type: string;
  metadata?: Record<string, any>;
}

export interface SearchRequest {
  query: string;
  top_k?: number;
  scope?: 'document' | 'page';
  doc_id?: string;
  selected_file_id?: string;
  filter_meta?: Record<string, any>;
}

export interface SearchHit {
  file_id: string;
  doc_id: string;
  page_number: number;
  title: string;
  snippet: string;
  similarity: number;
  highlights?: Array<{ start: number; end: number }>;
}

export interface SearchResponse {
  answer: string;
  hits: SearchHit[];
}

export interface SummarizeResponse {
  doc_id?: string;
  file_id?: string;
  page_number?: number;
  title?: string;
  summary: string;
  cached: boolean;
  source_pages: number;
}

export interface ChunkResponse {
  doc_id?: string;
  chunk_id?: string;
  page_number?: number;
  title?: string;
  text: string;
}

export const apiService = {
  // Upload ZIP file
  async uploadZip(file: File): Promise<UploadResponse> {
    const formData = new FormData();
    formData.append('file', file);
    
    // Use extended timeout for upload processing - 5 minutes (simplified approach is faster)
    const response = await api.post('/upload-zip', formData, {
      timeout: 300000, // 5 minutes for upload processing
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },

  // List all documents
  async getDocuments(): Promise<DocumentListResponse> {
    const response = await api.get('/documents');
    return response.data;
  },

  // Get specific document details
  async getDocument(docId: string): Promise<DocumentResponse> {
    const response = await api.get(`/documents/${docId}`);
    return response.data;
  },

  // Get page content
  async getPageContent(fileId: string): Promise<PageContentResponse> {
    const response = await api.get(`/page/${fileId}`);
    return response.data;
  },

  // Search documents
  async search(request: SearchRequest): Promise<SearchResponse> {
    const response = await api.post('/search', request);
    return response.data;
  },

  // Summarize page
  async summarizePage(fileId: string): Promise<SummarizeResponse> {
    const response = await api.get(`/summarize-page/${fileId}`);
    return response.data;
  },

  // Summarize entire document
  async summarizeDocument(docId: string): Promise<SummarizeResponse> {
    const response = await api.get(`/summarize-document/${docId}`);
    return response.data;
  },

  // Legacy compatibility functions
  async getChunk(chunkId: string): Promise<ChunkResponse> {
    const pageContent = await this.getPageContent(chunkId);
    return {
      doc_id: pageContent.doc_id,
      chunk_id: pageContent.file_id,
      page_number: pageContent.page_number,
      title: pageContent.title,
      text: pageContent.content,
    };
  },

  // Health check
  async healthCheck(): Promise<{ ok: boolean; version?: string; mode?: string }> {
    const response = await api.get('/healthz');
    return response.data;
  },
};