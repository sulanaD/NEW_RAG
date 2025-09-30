from fastapi import APIRouter, HTTPException
from app.db.supabase_client_simplified import get_document_file, get_document_files
from app.services.ai_ondemand import summarize_on_demand
from app.models.schemas import SummarizeResponse

router = APIRouter(prefix="", tags=["summarize"])

@router.get("/summarize-page/{file_id}", response_model=SummarizeResponse)
def summarize_page(file_id: str):
    """Summarize a specific document page using on-demand AI processing"""
    try:
        file_data = get_document_file(file_id)
        if not file_data:
            raise HTTPException(status_code=404, detail="Page not found")
        
        content = file_data.get("content", {})
        title = file_data["title"]
        text = content.get("text", "")
        
        if not text.strip():
            raise HTTPException(status_code=400, detail="No text content found in page")
        
        # Generate summary using AI
        summary = summarize_on_demand(text, title, target_words=140)
        
        return SummarizeResponse(
            doc_id=file_data["doc_id"],
            file_id=file_data["id"],
            page_number=file_data["page_number"],
            title=title,
            summary=summary,
            cached=False,  # We don't expose cache status to the client
            source_pages=1
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")


@router.get("/summarize-document/{doc_id}", response_model=SummarizeResponse)
def summarize_document(doc_id: str, max_pages: int = 10):
    """Summarize an entire document by combining multiple pages"""
    try:
        files = get_document_files(doc_id)
        if not files:
            raise HTTPException(status_code=404, detail="Document not found or has no content")
        
        # Limit the number of pages to prevent overwhelming the AI
        files = files[:max_pages]
        
        # Combine content from all pages
        combined_text = ""
        total_pages = len(files)
        doc_title = files[0]["title"].split(" (Page")[0] if files else "Document"  # Remove page numbers from title
        
        for file_data in files:
            content = file_data.get("content", {})
            text = content.get("text", "")
            if text.strip():
                page_header = f"\n\n--- Page {file_data['page_number']} ({file_data['title']}) ---\n"
                combined_text += page_header + text
        
        if not combined_text.strip():
            raise HTTPException(status_code=400, detail="No text content found in document")
        
        # Generate comprehensive summary
        target_words = min(300, 50 * total_pages)  # Scale summary length with document size
        summary = summarize_on_demand(combined_text, doc_title, target_words=target_words)
        
        return SummarizeResponse(
            doc_id=doc_id,
            file_id=None,  # This is a document-level summary
            page_number=None,
            title=f"{doc_title} (Document Summary)",
            summary=summary,
            cached=False,
            source_pages=total_pages
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating document summary: {str(e)}")


# Legacy compatibility endpoint
@router.get("/summarize-page-legacy/{chunk_id}", response_model=SummarizeResponse)
def summarize_page_legacy(chunk_id: str):
    """Legacy compatibility - redirects to new page summarization"""
    return summarize_page(chunk_id)