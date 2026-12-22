from groq import Groq
from config import settings

def get_client():
    return Groq(api_key=settings.groq_api_key)

def build_prompt(query: str, chunks: list) -> str:
    context_parts = []
    for i, chunk in enumerate(chunks):
        context_parts.append(
            f"[Source {i+1} - {chunk.get('document_name', 'Unknown')}]\n{chunk['text']}"
        )
    context = "\n\n".join(context_parts)

    prompt = f"""You are an enterprise HR assistant. Answer the employee's question using ONLY the provided context below.
If the answer is not in the context, say "I don't have enough information to answer this question."
Be clear, professional, and concise.

Context:
{context}

Question: {query}

Answer:"""
    return prompt

def generate_answer(query: str, chunks: list) -> dict:
    if not chunks:
        return {
            "answer": "No relevant documents found for your query. You may not have access to the required documents.",
            "sources": []
        }

    prompt = build_prompt(query, chunks)

    try:
        client = get_client()
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a helpful enterprise HR assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=500
        )
        answer = response.choices[0].message.content.strip()

    except Exception as e:
        print(f"Groq error: {e}")
        raise

    seen = set()
    sources = []
    for chunk in chunks:
        doc = chunk.get("document_name", "Unknown")
        if doc not in seen:
            seen.add(doc)
            sources.append({
                "document": doc,
                "role_required": chunk.get("role"),
            })

    return {
        "answer": answer,
        "sources": sources
    }