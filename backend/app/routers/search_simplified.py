import re
from typing import List
from fastapi import APIRouter, HTTPException
from app.db.supabase_client_simplified import (
    supabase, get_document_file, get_document_files, DOCUMENT_FILES_TABLE
)
from app.services.ai_ondemand import search_on_demand, answer_question_on_demand
from app.models.schemas import SearchRequest, SearchResponse, SearchHit, PageContentResponse

router = APIRouter(prefix="", tags=["search"])


@router.get("/page/{file_id}", response_model=PageContentResponse)
def get_page_content(file_id: str):
    """Get the content of a specific document page/file"""
    try:
        file_data = get_document_file(file_id)
        if not file_data:
            raise HTTPException(status_code=404, detail="Page not found")
        
        content = file_data.get("content", {})
        return PageContentResponse(
            file_id=file_data["id"],
            doc_id=file_data["doc_id"],
            source_path=file_data["source_path"],
            page_number=file_data["page_number"],
            title=file_data["title"],
            content=content.get("text", ""),
            file_type=content.get("file_type", "unknown"),
            metadata=content.get("metadata", {})
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving page content: {str(e)}")


@router.post("/search", response_model=SearchResponse)
def semantic_search(req: SearchRequest):
    """Perform semantic search using on-demand AI processing"""
    scope = (req.scope or "document").lower()

    # Page scope: search within a specific page/file
    if scope == "page":
        if not req.selected_file_id:
            raise HTTPException(status_code=400, detail="selected_file_id required when scope='page'")
        
        try:
            file_data = get_document_file(req.selected_file_id)
            if not file_data:
                raise HTTPException(status_code=404, detail="Page not found")
            
            content = file_data.get("content", {})
            text = content.get("text", "")
            
            # Use AI to analyze the page content for relevance
            documents = [{
                "id": file_data["id"],
                "title": file_data["title"],
                "content": content
            }]
            
            search_results = search_on_demand(req.query, documents, top_k=1)
            
            if search_results:
                result = search_results[0]
                
                # Generate highlights for the search terms
                terms = [t for t in re.split(r"[\s,.;:?]+", req.query) if len(t) >= 3]
                highlights = []
                if text and terms:
                    lower_text = text.lower()
                    for term in terms:
                        term_lower = term.lower()
                        start_pos = 0
                        while start_pos < len(lower_text):
                            pos = lower_text.find(term_lower, start_pos)
                            if pos == -1:
                                break
                            highlights.append({"start": pos, "end": pos + len(term)})
                            start_pos = pos + 1
                            if len(highlights) >= 10:
                                break
                        if len(highlights) >= 10:
                            break
                
                # Generate contextual answer
                citations = [{"page_number": file_data["page_number"], "file_id": file_data["id"]}]
                answer = answer_question_on_demand(req.query, [text], citations)
                
                hit = SearchHit(
                    file_id=file_data["id"],
                    doc_id=file_data["doc_id"],
                    page_number=file_data["page_number"],
                    title=file_data["title"],
                    snippet=result.get("snippet", text[:800]),
                    similarity=result.get("score", 1.0),
                    highlights=highlights or None
                )
                
                return SearchResponse(answer=answer, hits=[hit])
            else:
                # No relevant content found
                return SearchResponse(
                    answer="No relevant content found in the selected page for your query.",
                    hits=[]
                )
        
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error searching page: {str(e)}")

    # Document scope: search across all files in a document (or globally if no doc_id)
    try:
        if req.doc_id:
            # Search within a specific document
            files = get_document_files(req.doc_id)
            if not files:
                raise HTTPException(status_code=404, detail="Document not found or has no files")
        else:
            # Global search across all documents
            query_res = supabase.table(DOCUMENT_FILES_TABLE) \
                .select("*") \
                .limit(100) \
                .execute()  # Limit to prevent overwhelming the AI
            files = query_res.data or []
        
        if not files:
            return SearchResponse(
                answer="No documents found to search.",
                hits=[]
            )
        
        # Prepare documents for AI search
        documents = []
        for file_data in files:
            content = file_data.get("content", {})
            documents.append({
                "id": file_data["id"],
                "title": file_data["title"],
                "content": content,
                "doc_id": file_data["doc_id"],
                "page_number": file_data["page_number"],
                "source_path": file_data["source_path"]
            })
        
        # Perform AI-powered search
        search_results = search_on_demand(req.query, documents, top_k=req.top_k)
        
        # Convert results to SearchHit format
        hits = []
        contexts = []
        citations = []
        
        for result in search_results:
            file_id = result.get("id")
            # Find the original file data
            file_data = next((f for f in files if f["id"] == file_id), None)
            if file_data:
                content = file_data.get("content", {})
                text = content.get("text", "")
                
                # Generate highlights
                terms = [t for t in re.split(r"[\s,.;:?]+", req.query) if len(t) >= 3]
                highlights = []
                if text and terms:
                    lower_text = text.lower()
                    for term in terms:
                        term_lower = term.lower()
                        start_pos = 0
                        while start_pos < len(lower_text):
                            pos = lower_text.find(term_lower, start_pos)
                            if pos == -1:
                                break
                            highlights.append({"start": pos, "end": pos + len(term)})
                            start_pos = pos + 1
                            if len(highlights) >= 10:
                                break
                        if len(highlights) >= 10:
                            break
                
                hit = SearchHit(
                    file_id=file_data["id"],
                    doc_id=file_data["doc_id"],
                    page_number=file_data["page_number"],
                    title=file_data["title"],
                    snippet=result.get("snippet", text[:800]),
                    similarity=result.get("score", 0.0),
                    highlights=highlights or None
                )
                hits.append(hit)
                contexts.append(text)
                citations.append({
                    "page_number": file_data["page_number"],
                    "file_id": file_data["id"]
                })
        
        # Generate comprehensive answer using all relevant contexts
        if contexts:
            answer = answer_question_on_demand(req.query, contexts, citations)
        else:
            answer = "No relevant documents found for your query."
        
        return SearchResponse(answer=answer, hits=hits)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error performing search: {str(e)}")


# Legacy compatibility endpoint
@router.get("/chunk/{chunk_id}")
def get_chunk(chunk_id: str):
    """Legacy compatibility - redirects to new page endpoint"""
    return get_page_content(chunk_id)