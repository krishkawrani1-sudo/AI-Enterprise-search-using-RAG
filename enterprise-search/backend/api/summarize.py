import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from groq import Groq
from ingestion.loader import load_document
from auth.rbac import require_role
from config import settings

router = APIRouter()

UPLOAD_DIR = "./temp_summaries"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def get_groq_client():
    return Groq(api_key=settings.groq_api_key)

@router.post("/summarize")
async def summarize_document(
    file: UploadFile = File(...),
    current_user: dict = Depends(require_role(["employee", "hr", "admin"]))
):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".pdf", ".docx"]:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX supported")

    # Save file temporarily
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        # Extract text using existing loader
        docs = load_document(file_path)
        full_text = " ".join([doc.page_content for doc in docs])

        # Limit to first 3000 words to stay within token limits
        words = full_text.split()[:3000]
        trimmed_text = " ".join(words)

        if not trimmed_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from document")

        # Send to Groq for summarization
        client = get_groq_client()
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert document summarizer. Provide clear, structured summaries with key points."
                },
                {
                    "role": "user",
                    "content": f"""Please summarize the following document. Structure your summary as:
1. **Overview** - 2-3 sentences about what this document is
2. **Key Points** - bullet points of the most important information
3. **Important Details** - any specific numbers, dates, or rules mentioned

Document:
{trimmed_text}"""
                }
            ],
            temperature=0.3,
            max_tokens=800
        )

        summary = response.choices[0].message.content.strip()

        return {
            "filename": file.filename,
            "summary": summary,
            "word_count": len(words),
            "summarized_by": current_user.get("username")
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        # Always delete temp file
        if os.path.exists(file_path):
            os.remove(file_path)