
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

from pathlib import Path
import uuid
import hashlib

from app.agent.rag_agent import ask_agent
from app.ingestion.loader import load_pdf
from app.ingestion.chunker import create_chunks
from app.retrieval.vector_store import add_documents_to_store, vector_store

from fastapi import Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

# Create FastAPI application
app = FastAPI(
    title="RAG Agent API",
    description="An AI-powered RAG application",
    version="1.0.0"
)

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

templates = Jinja2Templates(directory="app/templates")


@app.on_event("startup")
def index_sample_pdf():
    existing = vector_store.get(limit=1)

    if existing.get("ids"):
        print("Documents already exist in ChromaDB.")
        return

    sample_path = Path("data/documents/sample.pdf")

    if sample_path.exists():
        print("Indexing sample PDF...")

        documents = load_pdf(sample_path)
        chunks = create_chunks(documents)

        for chunk in chunks:
            chunk.metadata["source"] = sample_path.name

        ids = add_documents_to_store(chunks)

        print(f"Sample PDF indexed successfully: {len(ids)} vectors")
    else:
        print("Sample PDF not found.")


# Define request structure
class QuestionRequest(BaseModel):
    question: str


# Home route
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )

# Ask question endpoint
@app.post("/ask")
def ask_question(request: QuestionRequest):

    result = ask_agent(request.question)

    return {
        "question": request.question,
        "answer": result["answer"],
        "sources": result["sources"]
    }


# PDF Upload Endpoint
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Please select a PDF file."
        )

    original_filename = Path(file.filename).name

    if not original_filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    file_content = await file.read()

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    # Maximum file size: 20 MB
    if len(file_content) > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File size must be less than 20 MB."
        )

    # Generate unique SHA-256 fingerprint
    file_hash = hashlib.sha256(file_content).hexdigest()

    # Check whether this PDF already exists in ChromaDB
    existing = vector_store.get(
        where={"file_hash": file_hash},
        limit=1
    )

    if existing.get("ids"):
        return {
            "message": "This PDF has already been uploaded!",
            "filename": original_filename,
            "duplicate": True,
            "vectors_stored": 0
        }

    # Create upload directory
    upload_dir = Path("data/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique file name
    unique_filename = f"{uuid.uuid4().hex}_{original_filename}"
    file_path = upload_dir / unique_filename

    try:

        # Save uploaded PDF
        file_path.write_bytes(file_content)

        print("\nUploaded File:", original_filename)

        # Step 1: Load PDF
        documents = load_pdf(file_path)

        # Step 2: Create chunks
        chunks = create_chunks(documents)

        # Preserve metadata
        for chunk in chunks:
            chunk.metadata["source"] = original_filename
            chunk.metadata["file_hash"] = file_hash

        # Step 3: Store vectors
        ids = add_documents_to_store(chunks)

        return {
            "message": "PDF uploaded and processed successfully!",
            "filename": original_filename,
            "duplicate": False,
            "total_pages": len(documents),
            "total_chunks": len(chunks),
            "vectors_stored": len(ids)
        }

    except Exception as error:

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=400,
            detail=f"PDF processing failed: {str(error)}"
        )

    finally:
        await file.close()
