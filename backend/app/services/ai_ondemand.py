"""
On-demand AI processing services for document parsing, search, and summarization
This replaces the previous vector-based approach with real-time AI processing
"""

import re
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from app.config import OPENAI_API_KEY
from app.db.supabase_client_simplified import get_cached_result, cache_result
import openai

logger = logging.getLogger(__name__)

# Configure OpenAI
openai.api_key = OPENAI_API_KEY

def parse_document_on_demand(content: str, file_type: str, filename: str) -> Dict[str, Any]:
    """
    Parse document content on demand - extract structure, metadata, etc.
    This replaces the upfront parsing with real-time processing
    """
    # Check cache first
    cached = get_cached_result("parse", content, file_type=file_type, filename=filename)
    if cached:
        return cached
    
    try:
        # Use AI to extract structure and metadata
        prompt = f"""
        Analyze this document content and extract useful metadata:
        
        Filename: {filename}
        File type: {file_type}
        
        Content:
        {content[:3000]}{'...' if len(content) > 3000 else ''}
        
        Please extract:
        1. A descriptive title (if not obvious from filename)
        2. Document type/category
        3. Key topics or subjects
        4. Language
        5. Estimated reading time
        6. Any special formatting or structure notes
        
        Return as JSON format.
        """
        
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a document analysis expert. Extract metadata from documents and return it in clean JSON format."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,
            temperature=0.1
        )
        
        # Parse the AI response
        ai_response = response.choices[0].message.content.strip()
        
        # Try to extract JSON from the response
        try:
            import json
            # Find JSON in the response
            json_start = ai_response.find('{')
            json_end = ai_response.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                metadata = json.loads(ai_response[json_start:json_end])
            else:
                # Fallback to basic parsing
                metadata = {
                    "title": filename,
                    "type": file_type,
                    "topics": [],
                    "language": "en",
                    "reading_time": len(content.split()) // 200,  # rough estimate
                    "structure": "plain"
                }
        except json.JSONDecodeError:
            # Fallback metadata
            metadata = {
                "title": filename,
                "type": file_type,
                "topics": [],
                "language": "en", 
                "reading_time": len(content.split()) // 200,
                "structure": "plain"
            }
        
        # Cache the result
        cache_result("parse", content, metadata, expires_hours=168, file_type=file_type, filename=filename)  # Cache for 1 week
        
        return metadata
        
    except Exception as e:
        logger.error(f"Error in AI parsing: {str(e)}")
        # Return basic metadata as fallback
        return {
            "title": filename,
            "type": file_type,
            "topics": [],
            "language": "en",
            "reading_time": len(content.split()) // 200,
            "structure": "plain",
            "error": str(e)
        }


def search_on_demand(query: str, documents: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Perform semantic search on documents using AI
    This replaces vector similarity search with real-time AI analysis
    """
    # Create a combined content string for caching
    combined_content = query + "|||" + json.dumps([{
        "id": doc.get("id"),
        "title": doc.get("title", ""),
        "content": doc.get("content", {}).get("text", "")[:1000]  # First 1000 chars for cache key
    } for doc in documents])
    
    # Check cache
    cached = get_cached_result("search", combined_content, query=query, top_k=top_k)
    if cached:
        return cached
    
    try:
        # Use AI to analyze relevance
        documents_text = ""
        for i, doc in enumerate(documents):
            content = doc.get("content", {})
            text = content.get("text", "")[:2000]  # Limit text length for API
            title = content.get("title") or doc.get("title", f"Document {i+1}")
            documents_text += f"\n\n--- Document {i+1} (ID: {doc.get('id')}) ---\nTitle: {title}\nContent: {text}"
        
        prompt = f"""
        User Query: "{query}"
        
        Available Documents:
        {documents_text}
        
        Please analyze which documents are most relevant to the user's query and rank them by relevance.
        For each relevant document, provide:
        1. Document ID
        2. Relevance score (0.0 to 1.0)
        3. A short snippet showing why it's relevant
        4. Key terms that match
        
        Return the top {top_k} most relevant documents in JSON format as an array of objects with keys: id, score, snippet, highlights.
        """
        
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a document search expert. Analyze document relevance and return structured JSON results."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.1
        )
        
        ai_response = response.choices[0].message.content.strip()
        
        # Parse AI response
        try:
            import json
            json_start = ai_response.find('[')
            json_end = ai_response.rfind(']') + 1
            if json_start >= 0 and json_end > json_start:
                results = json.loads(ai_response[json_start:json_end])
            else:
                # Fallback to simple text matching
                results = _fallback_search(query, documents, top_k)
        except json.JSONDecodeError:
            results = _fallback_search(query, documents, top_k)
        
        # Cache the result
        cache_result("search", combined_content, results, expires_hours=1, query=query, top_k=top_k)  # Cache for 1 hour
        
        return results
        
    except Exception as e:
        logger.error(f"Error in AI search: {str(e)}")
        return _fallback_search(query, documents, top_k)


def _fallback_search(query: str, documents: List[Dict[str, Any]], top_k: int) -> List[Dict[str, Any]]:
    """Fallback search using simple text matching"""
    query_terms = set(query.lower().split())
    results = []
    
    for doc in documents:
        content = doc.get("content", {})
        text = content.get("text", "").lower()
        title = (content.get("title") or doc.get("title", "")).lower()
        
        # Simple relevance scoring
        matches = sum(1 for term in query_terms if term in text or term in title)
        score = matches / len(query_terms) if query_terms else 0
        
        if score > 0:
            # Find a relevant snippet
            snippet = text[:500]
            results.append({
                "id": doc.get("id"),
                "score": score,
                "snippet": snippet,
                "highlights": []
            })
    
    # Sort by score and return top_k
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]


def summarize_on_demand(content: str, title: str = "", target_words: int = 150) -> str:
    """
    Generate summary of content on demand
    This replaces pre-computed summaries with real-time AI summarization
    """
    # Check cache
    cached = get_cached_result("summarize", content, title=title, target_words=target_words)
    if cached:
        return cached.get("summary", "")
    
    try:
        prompt = f"""
        Please provide a concise summary of the following document in approximately {target_words} words.
        
        Title: {title}
        
        Content:
        {content[:4000]}{'...' if len(content) > 4000 else ''}
        
        Summary should:
        - Capture the main points and key information
        - Be well-structured and readable
        - Stay within the word limit
        - Focus on the most important aspects
        """
        
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": f"You are an expert at creating concise, informative summaries. Keep summaries to approximately {target_words} words."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=max(target_words * 2, 300),  # Allow some buffer
            temperature=0.3
        )
        
        summary = response.choices[0].message.content.strip()
        
        # Cache the result
        result = {"summary": summary}
        cache_result("summarize", content, result, expires_hours=24, title=title, target_words=target_words)
        
        return summary
        
    except Exception as e:
        logger.error(f"Error in AI summarization: {str(e)}")
        # Fallback to simple truncation
        words = content.split()
        if len(words) <= target_words:
            return content
        else:
            return " ".join(words[:target_words]) + "..."


def answer_question_on_demand(question: str, contexts: List[str], citations: Optional[List[Dict]] = None) -> str:
    """
    Generate an answer based on provided contexts
    This replaces the vector-based RAG with real-time contextual answering
    """
    combined_context = "\n\n".join(contexts)
    
    # Check cache
    cached = get_cached_result("answer", combined_context, question=question)
    if cached:
        return cached.get("answer", "")
    
    try:
        # Prepare context with citations if available
        context_text = ""
        for i, context in enumerate(contexts):
            citation_info = ""
            if citations and i < len(citations):
                citation_info = f" [Page {citations[i].get('page_number', 'N/A')}]"
            context_text += f"\n\n--- Context {i+1}{citation_info} ---\n{context}"
        
        prompt = f"""
        Based on the following document contexts, please answer the user's question accurately and concisely.
        
        Question: {question}
        
        Available contexts:
        {context_text}
        
        Please provide a helpful answer based on the provided information. If the contexts don't contain enough information to answer the question completely, say so. Include page references when applicable.
        """
        
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that answers questions based on provided document contexts. Always be accurate and cite sources when available."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=800,
            temperature=0.2
        )
        
        answer = response.choices[0].message.content.strip()
        
        # Cache the result
        result = {"answer": answer}
        cache_result("answer", combined_context, result, expires_hours=2, question=question)
        
        return answer
        
    except Exception as e:
        logger.error(f"Error in AI answer generation: {str(e)}")
        return f"I apologize, but I encountered an error while processing your question: {str(e)}"


# Legacy compatibility functions (to minimize breaking changes)
def embed(texts: List[str]) -> List[List[float]]:
    """Legacy compatibility - not used in new simplified approach"""
    logger.warning("embed() called but not needed in simplified approach")
    return [[0.0] * 1536 for _ in texts]  # Return dummy embeddings


def gen_title(content: str) -> str:
    """Generate a title for content"""
    try:
        metadata = parse_document_on_demand(content, "unknown", "untitled")
        return metadata.get("title", "Untitled")
    except Exception:
        return "Untitled"


def rag_answer(query: str, contexts: List[str], citations: Optional[List[Dict]] = None) -> str:
    """Legacy compatibility wrapper"""
    return answer_question_on_demand(query, contexts, citations)


def page_summary(title: str, content: str, target_words: int = 140) -> str:
    """Legacy compatibility wrapper"""
    return summarize_on_demand(content, title, target_words)