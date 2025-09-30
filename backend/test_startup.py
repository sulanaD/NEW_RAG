"""
Test startup script to verify server can start without database connections
"""
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Mock the database client to avoid connection issues during startup
import app.db.supabase_client_simplified as db_client

# Mock the key functions
def mock_insert_document(*args, **kwargs):
    return "test-doc-id"

def mock_insert_document_files(*args, **kwargs):
    pass

def mock_update_page_count(*args, **kwargs):
    pass

# Replace with mocks
db_client.insert_document = mock_insert_document
db_client.insert_document_files = mock_insert_document_files  
db_client.update_page_count = mock_update_page_count

print("🚀 Starting test server with mocked database...")

if __name__ == "__main__":
    import uvicorn
    from app.main import app
    
    uvicorn.run(
        app,
        host="127.0.0.1", 
        port=8000,
        reload=False,  # Disable reload for testing
        log_level="info"
    )