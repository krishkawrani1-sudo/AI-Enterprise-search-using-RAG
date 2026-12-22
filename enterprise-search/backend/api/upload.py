import os
import shutil
import numpy as np
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from ingestion.loader import load_document
from ingestion.chunker import split_documents
from ingestion.embedder import embed_chunks
from vectorstore.faiss_store import create_faiss_index, save_faiss_index
from vectorstore.mongo_store import store_chunks, get_document_info, delete_chunks_by_document
from auth.rbac import require_role
from config import settings

router = APIRouter()

UPLOAD_DIR = "./uploaded_docs"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    role: str = Form(...),         # "employee", "hr", or "admin"
    current_user: dict = Depends(require_role(["admin"]))
):
    # Validate role value
    if role not in ["employee", "hr", "admin"]:
        raise HTTPException(status_code=400, detail="Role must be employee, hr, or admin")

    # Validate file type
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".pdf", ".docx"]:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")

    # Save uploaded file temporarily
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        # Pipeline: load → chunk → embed → store
        docs = load_document(file_path)
        chunks = split_documents(docs)
        texts, embeddings = embed_chunks(chunks)
        embeddings = np.array(embeddings).astype(np.float32)

        # Get document name without extension
        doc_name = os.path.splitext(file.filename)[0]

        # Store in FAISS
        index = create_faiss_index(embeddings)
        save_faiss_index(index, doc_name)

        # Store in MongoDB
        faiss_indices = list(range(len(texts)))
        store_chunks(texts, faiss_indices, role, doc_name)

        return {
            "message": "Document uploaded successfully",
            "document": doc_name,
            "role": role,
            "chunks_created": len(texts)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents")
async def list_documents(
    current_user: dict = Depends(require_role(["admin"]))
):
    docs = get_document_info()
    return {"documents": docs}

@router.delete("/documents/{document_name}")
async def delete_document(
    document_name: str,
    current_user: dict = Depends(require_role(["admin"]))
):
    delete_chunks_by_document(document_name)
    # Also delete FAISS index file
    index_path = os.path.join(settings.faiss_index_dir, f"{document_name}.index")
    if os.path.exists(index_path):
        os.remove(index_path)
    return {"message": f"Document '{document_name}' deleted successfully"}