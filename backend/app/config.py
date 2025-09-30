import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Find and load .env file from backend directory
backend_dir = Path(__file__).parent.parent
env_file = backend_dir / ".env"

print(f"🔍 Loading environment from: {env_file.absolute()}")
print(f"   .env file exists: {env_file.exists()}")

# Load environment variables from .env file
if env_file.exists():
    load_dotenv(env_file)
    print("✅ .env file loaded successfully")
else:
    print("⚠️ .env file not found, using system environment variables")
    load_dotenv()  # Try to load from default locations

def _split_csv(value: str | None) -> List[str]:
    return [x.strip() for x in (value or "").split(",") if x.strip()]

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY", "")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL_SUMMARY = os.getenv("OPENAI_MODEL_SUMMARY", "gpt-4o-mini")
OPENAI_MODEL_RAG = os.getenv("OPENAI_MODEL_RAG", "gpt-4o-mini")
OPENAI_EMBED_MODEL = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")

CORS_ORIGINS = _split_csv(os.getenv("CORS_ORIGINS", "*"))

# File upload settings
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", "524288000"))  # 500MB in bytes
MAX_REQUEST_SIZE = int(os.getenv("MAX_REQUEST_SIZE", "524288000"))  # 500MB in bytes

