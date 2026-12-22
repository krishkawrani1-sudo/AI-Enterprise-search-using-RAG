from sentence_transformers import SentenceTransformer
from langchain_core.documents import Document

model = SentenceTransformer("all-MiniLM-L6-v2")  # 384-dim model

def get_embeddings(texts: list[str]) -> list:
    embeddings = model.encode(texts, show_progress_bar=True)
    return embeddings

def embed_chunks(chunks: list[Document]) -> tuple[list[str], list]:
    texts = [chunk.page_content for chunk in chunks]
    embeddings = get_embeddings(texts)
    return texts, embeddings