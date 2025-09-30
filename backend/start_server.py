#!/usr/bin/env python3
"""
Startup script for the simplified RAG backend
"""
import sys
import os
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Now import and run the app
if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting RAG Backend with simplified on-demand processing")
    print(f"📁 Backend directory: {backend_dir}")
    print(f"🐍 Python path: {sys.path[0]}")
    
    uvicorn.run(
        "app.main:app",  # Use import string for proper reload
        host="127.0.0.1",
        port=8000,
        reload=True,
        reload_dirs=[str(backend_dir)],
        log_level="info"
    )