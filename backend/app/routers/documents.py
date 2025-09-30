from fastapi import APIRouter, HTTPException
from app.db.supabase_client_simplified import supabase
from app.models.schemas import DocumentResponse, DocumentListResponse

router = APIRouter(prefix="", tags=["documents"])

@router.get("/documents", response_model=DocumentListResponse)
def list_documents():
    """List all uploaded documents with their basic information"""
    try:
        res = supabase.table("documents") \
            .select("id, name, file_count, page_count, created_at, meta") \
            .order("created_at", desc=True) \
            .execute()
        
        documents = []
        for doc in res.data or []:
            # Get file structure from document pages
            pages_res = supabase.table("document_files") \
                .select("source_path, page_number, title") \
                .eq("doc_id", doc["id"]) \
                .order("source_path, page_number") \
                .execute()
            
            pages = []
            for page in pages_res.data or []:
                pages.append({
                    "source_path": page["source_path"],
                    "page_number": page["page_number"],
                    "title": page["title"]
                })
            
            documents.append({
                "id": doc["id"],
                "name": doc["name"],
                "file_count": doc["file_count"],
                "page_count": doc["page_count"],
                "created_at": doc["created_at"],
                "pages": pages
            })
        
        return DocumentListResponse(documents=documents)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving documents: {str(e)}")

@router.get("/documents/{doc_id}", response_model=DocumentResponse)
def get_document(doc_id: str):
    """Get detailed information about a specific document"""
    try:
        # Get document metadata
        doc_res = supabase.table("documents") \
            .select("id, name, file_count, page_count, created_at, meta") \
            .eq("id", doc_id) \
            .single() \
            .execute()
        
        if not doc_res.data:
            raise HTTPException(status_code=404, detail="Document not found")
        
        doc = doc_res.data
        
        # Get document files/pages
        pages_res = supabase.table("document_files") \
            .select("id, source_path, page_number, title, content") \
            .eq("doc_id", doc_id) \
            .order("source_path, page_number") \
            .execute()
        
        pages = []
        for page in pages_res.data or []:
            pages.append({
                "id": page["id"],
                "source_path": page["source_path"],
                "page_number": page["page_number"], 
                "title": page["title"],
                "content": page["content"]
            })
        
        return DocumentResponse(
            id=doc["id"],
            name=doc["name"],
            file_count=doc["file_count"],
            page_count=doc["page_count"],
            created_at=doc["created_at"],
            meta=doc["meta"],
            pages=pages
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving document: {str(e)}")