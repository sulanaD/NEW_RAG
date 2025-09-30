from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import JSONResponse
import logging
from app.config import CORS_ORIGINS, MAX_FILE_SIZE, MAX_REQUEST_SIZE

# Import simplified routers
from app.routers.upload_simplified import router as upload_router
from app.routers.summarize_simplified import router as summarize_router
from app.routers.search_simplified import router as search_router
from app.routers.documents import router as documents_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Document Intelligence API - Simplified",
    description="RAG system with on-demand processing - stores whole documents and processes them when accessed",
    version="2.0.0"
)

# Middleware to handle large request bodies
@app.middleware("http")
async def limit_request_size(request: Request, call_next):
    """Middleware to handle request size limiting and provide better error messages"""
    
    # Check Content-Length header
    content_length = request.headers.get('content-length')
    if content_length:
        content_length = int(content_length)
        logger.info(f"📏 Request size: {content_length} bytes ({content_length / (1024*1024):.2f} MB)")
        
        if content_length > MAX_REQUEST_SIZE:
            max_mb = MAX_REQUEST_SIZE // (1024 * 1024)
            logger.warning(f"❌ Request too large: {content_length} > {MAX_REQUEST_SIZE}")
            return JSONResponse(
                status_code=413,
                content={
                    "detail": f"Request too large. Size: {content_length//(1024*1024)}MB, Maximum allowed: {max_mb}MB"
                }
            )
    
    response = await call_next(request)
    return response

# Error handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"❌ Validation error: {exc}")
    return JSONResponse(
        status_code=422,
        content={"detail": f"Request validation failed: {str(exc)}"}
    )

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    logger.error(f"❌ HTTP error {exc.status_code}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS if CORS_ORIGINS else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/healthz")
@app.get("/health")
def health():
    return {
        "ok": True,
        "version": "2.0.0-simplified",
        "mode": "on-demand processing",
        "max_file_size_mb": MAX_FILE_SIZE // (1024 * 1024),
        "max_request_size_mb": MAX_REQUEST_SIZE // (1024 * 1024),
        "max_file_size_bytes": MAX_FILE_SIZE,
        "max_request_size_bytes": MAX_REQUEST_SIZE
    }

@app.get("/debug/config")
def debug_config():
    """Debug endpoint to check server configuration"""
    return {
        "version": "2.0.0-simplified",
        "processing_mode": "on-demand",
        "changes": [
            "Documents stored as whole files without preprocessing",
            "AI processing happens on-demand when accessing content",
            "No vector embeddings generated upfront",
            "Caching system for AI results"
        ],
        "file_limits": {
            "max_file_size_bytes": MAX_FILE_SIZE,
            "max_file_size_mb": MAX_FILE_SIZE // (1024 * 1024),
            "max_request_size_bytes": MAX_REQUEST_SIZE,
            "max_request_size_mb": MAX_REQUEST_SIZE // (1024 * 1024),
        },
        "cors_origins": CORS_ORIGINS,
        "supported_file_types": [".pdf", ".docx", ".txt"],
        "endpoints": {
            "upload": "/upload-zip",
            "documents": "/documents", 
            "search": "/search",
            "summarize_page": "/summarize-page/{file_id}",
            "summarize_document": "/summarize-document/{doc_id}",
            "page_content": "/page/{file_id}"
        }
    }

@app.get("/")
def root():
    return {
        "message": "Document Intelligence API - Simplified Version",
        "version": "2.0.0",
        "docs": "/docs",
        "health": "/health"
    }

# Register feature routers
app.include_router(upload_router)
app.include_router(documents_router)
app.include_router(search_router)
app.include_router(summarize_router)

logger.info("🚀 Document Intelligence API started with simplified on-demand processing")
logger.info("💡 Documents are stored whole and processed when accessed")
logger.info("📚 Visit /docs for API documentation")