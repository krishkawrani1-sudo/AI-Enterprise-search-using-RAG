from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from search.retriever import retrieve_chunks
from search.generator import generate_answer
from auth.rbac import require_role


router = APIRouter()

class SearchRequest(BaseModel):
    query: str
    top_k: int = 5

@router.post("/search")
def search(
    req: SearchRequest,
    current_user: dict = Depends(require_role(["employee", "hr", "admin"]))
):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    user_role = current_user.get("role")
    username = current_user.get("username")

    print(f"Search by {username} (role: {user_role}): {req.query}")

    # Step 1: Retrieve relevant chunks (with RBAC)
    chunks = retrieve_chunks(req.query, user_role, top_k=req.top_k)

    # Step 2: Generate answer with OpenAI
    result = generate_answer(req.query, chunks)
    
    return {
        "query": req.query,
        "answer": result["answer"],
        "sources": result["sources"],
        "chunks_used": len(chunks),
        "user_role": user_role
    }

@router.get("/search/health")
def search_health(
    current_user: dict = Depends(require_role(["employee", "hr", "admin"]))
):
    from search.retriever import get_available_indexes
    indexes = get_available_indexes()
    return {
        "status": "ok",
        "available_indexes": indexes,
        "user": current_user.get("username"),
        "role": current_user.get("role")
    }