from supabase import create_client, Client
from app.config import SUPABASE_URL, SUPABASE_SERVICE_KEY, SUPABASE_ANON_KEY
import requests
import uuid
import hashlib
import json
import os
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta

# Initialize table references for simplified schema
DOCUMENTS_TABLE = "documents"
DOCUMENT_FILES_TABLE = "document_files"
AI_CACHE_TABLE = "ai_cache"

# Debug: Print environment status
print(f"🔍 Environment Debug:")
print(f"   SUPABASE_URL: {'✓ Set' if SUPABASE_URL else '✗ Missing'}")
print(f"   SUPABASE_SERVICE_KEY: {'✓ Set' if SUPABASE_SERVICE_KEY else '✗ Missing'}")
print(f"   SUPABASE_ANON_KEY: {'✓ Set' if SUPABASE_ANON_KEY else '✗ Missing'}")

# Validate we have credentials; fail fast if not present or clearly invalid
if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    env_file_path = os.path.join(os.path.dirname(__file__), "..", "..", ".env")
    print(f"❌ Supabase credentials missing!")
    print(f"   Expected .env file at: {os.path.abspath(env_file_path)}")
    print(f"   File exists: {os.path.exists(env_file_path)}")
    print(f"   Current working directory: {os.getcwd()}")
    raise RuntimeError("Supabase credentials missing. Set SUPABASE_URL and SUPABASE_SERVICE_KEY in your environment (.env).")

if SUPABASE_URL.startswith("https://test."):
    print("⚠️ Supabase test URL detected. Please set a real SUPABASE_URL in .env.")

if SUPABASE_SERVICE_KEY.startswith("dummy_"):
    print("⚠️ Supabase service key looks like a dummy value. Set the real SUPABASE_SERVICE_KEY in .env.")

# REST access validation - only if we have proper credentials
supabase = None  # Initialize as None
connection_error = None

if SUPABASE_URL and SUPABASE_SERVICE_KEY and not SUPABASE_URL.startswith("https://test.") and not SUPABASE_SERVICE_KEY.startswith("dummy_"):
    rest_check_url = f"{SUPABASE_URL}/rest/v1/{DOCUMENTS_TABLE}?select=id&limit=1"
    print(f"🧪 Testing REST access to {rest_check_url} using provided keys...")

    try:
        resp = requests.get(rest_check_url, headers={"apikey": SUPABASE_ANON_KEY}, timeout=10)
    except Exception as e:
        print(f"⚠️ Could not reach Supabase (will fail at runtime): {e}")
        connection_error = e
        resp = None

    if resp and (resp.status_code == 200 or resp.status_code == 204):
        print("✅ REST check passed using publishable key (apikey header)")
    elif resp:
        # If publishable key didn't work, try using both apikey and Authorization (service key)
        try:
            resp2 = requests.get(rest_check_url, headers={"apikey": SUPABASE_ANON_KEY, "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}"}, timeout=10)
        except Exception as e:
            print(f"⚠️ Could not reach Supabase with combined headers (will fail at runtime): {e}")
            connection_error = e
            resp2 = None
        
        if resp2 and resp2.status_code in (200, 204):
            print("✅ REST check passed using publishable + service key (apikey + Authorization)")
        else:
            # Don't fail import, just warn
            if resp2:
                error_msg = f"Supabase REST check returned status {resp2.status_code}: {resp2.text[:200]}"
                print(f"⚠️ {error_msg}")
                connection_error = error_msg
            print("⚠️ Database operations will fail at runtime. Check your Supabase credentials.")
else:
    print("⚠️ Supabase credentials incomplete. Database operations will fail at runtime.")
    connection_error = "Incomplete credentials"

# Initialize the Supabase client - only if we have good credentials
if not connection_error:
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
        print(f"✅ Connected to Supabase (REST OK). Created supabase client for {SUPABASE_URL}")
    except Exception as e:
        print(f"⚠️ Supabase client creation failed (will fail at runtime): {e}")
        connection_error = e
        supabase = None
else:
    print("⚠️ Skipping Supabase client creation due to connection issues")
    supabase = None


def insert_document(name: str, file_count: int, meta: dict) -> str:
    """Insert a new document record"""
    if supabase is None:
        raise RuntimeError(f"Supabase not available: {connection_error}")
        
    r = supabase.table(DOCUMENTS_TABLE).insert({
        "name": name, 
        "file_count": file_count, 
        "meta": meta
    }).execute()
    
    data = getattr(r, "data", None)
    if data is None:
        try:
            data = r.get("data")
        except Exception:
            data = None
    if not data:
        raise RuntimeError(f"Failed to insert document, unexpected response: {r}")
    return data[0]["id"]


def update_page_count(doc_id: str, page_count: int) -> None:
    """Update the page count for a document"""
    r = supabase.table(DOCUMENTS_TABLE).update({
        "page_count": page_count
    }).eq("id", doc_id).execute()
    
    data = getattr(r, "data", None)
    if data is None:
        try:
            data = r.get("data")
        except Exception:
            data = None
    
    status = getattr(r, "status_code", None) or getattr(r, "status", None)
    if data is None and status and int(status) >= 400:
        raise RuntimeError(f"Failed to update page_count for {doc_id}: status={status}, resp={r}")


def insert_document_files(files: List[dict]) -> None:
    """Insert document files without preprocessing"""
    # files: [{doc_id, source_path, page_number, title, content}]
    r = supabase.table(DOCUMENT_FILES_TABLE).insert(files).execute()
    
    data = getattr(r, "data", None)
    if data is None:
        try:
            data = r.get("data")
        except Exception:
            data = None
    
    status = getattr(r, "status_code", None) or getattr(r, "status", None)
    if data is None and status and int(status) >= 400:
        raise RuntimeError(f"Failed to insert document files: status={status}, resp={r}")


def get_document_file(file_id: str) -> Optional[dict]:
    """Get a specific document file by ID"""
    try:
        r = supabase.table(DOCUMENT_FILES_TABLE) \
            .select("*") \
            .eq("id", file_id) \
            .single() \
            .execute()
        return r.data
    except Exception:
        return None


def get_document_files(doc_id: str) -> List[dict]:
    """Get all files for a document"""
    try:
        r = supabase.table(DOCUMENT_FILES_TABLE) \
            .select("*") \
            .eq("doc_id", doc_id) \
            .order("source_path, page_number") \
            .execute()
        return r.data or []
    except Exception:
        return []


def search_document_files(doc_id: str, query: str, top_k: int = 5) -> List[dict]:
    """Search document files (simple text search, to be enhanced with AI)"""
    try:
        # For now, do a simple text search in content
        # This will be replaced with AI-powered search on demand
        r = supabase.table(DOCUMENT_FILES_TABLE) \
            .select("*") \
            .eq("doc_id", doc_id) \
            .ilike("content->>text", f"%{query}%") \
            .limit(top_k) \
            .execute()
        return r.data or []
    except Exception:
        return []


# AI Cache functions for performance optimization
def _make_cache_key(cache_type: str, **kwargs) -> str:
    """Generate a cache key from parameters"""
    key_data = {"type": cache_type, **kwargs}
    key_str = json.dumps(key_data, sort_keys=True)
    return hashlib.sha256(key_str.encode()).hexdigest()


def _make_content_hash(content: str) -> str:
    """Generate a hash of content"""
    return hashlib.sha256(content.encode()).hexdigest()


def get_cached_result(cache_type: str, content: str, **params) -> Optional[dict]:
    """Get cached AI result if available and not expired"""
    cache_key = _make_cache_key(cache_type, **params)
    content_hash = _make_content_hash(content)
    
    try:
        r = supabase.table(AI_CACHE_TABLE) \
            .select("*") \
            .eq("cache_key", cache_key) \
            .eq("input_hash", content_hash) \
            .eq("cache_type", cache_type) \
            .single() \
            .execute()
        
        if r.data:
            # Check if expired
            if r.data.get("expires_at"):
                expires_at = datetime.fromisoformat(r.data["expires_at"].replace('Z', '+00:00'))
                if expires_at < datetime.now():
                    # Expired, delete it
                    supabase.table(AI_CACHE_TABLE).delete().eq("id", r.data["id"]).execute()
                    return None
            
            return r.data["result"]
    except Exception:
        pass
    
    return None


def cache_result(cache_type: str, content: str, result: dict, expires_hours: int = 24, **params) -> None:
    """Cache an AI result"""
    cache_key = _make_cache_key(cache_type, **params)
    content_hash = _make_content_hash(content)
    expires_at = datetime.now() + timedelta(hours=expires_hours)
    
    try:
        # Upsert the cache entry
        supabase.table(AI_CACHE_TABLE).upsert({
            "cache_key": cache_key,
            "cache_type": cache_type,
            "input_hash": content_hash,
            "result": result,
            "expires_at": expires_at.isoformat()
        }).execute()
    except Exception:
        # Cache failures shouldn't break the main functionality
        pass


def clean_expired_cache() -> int:
    """Clean expired cache entries"""
    try:
        r = supabase.rpc("clean_expired_cache").execute()
        return r.data or 0
    except Exception:
        return 0