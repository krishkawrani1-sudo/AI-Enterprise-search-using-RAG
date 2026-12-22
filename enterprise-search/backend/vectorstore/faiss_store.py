import faiss
import numpy as np
import os
from config import settings

def create_faiss_index(embeddings: np.ndarray) -> faiss.IndexFlatL2:
    dimension = embeddings.shape[1]  # 384
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings.astype(np.float32))
    print(f"FAISS index created with {index.ntotal} vectors")
    return index

def save_faiss_index(index: faiss.IndexFlatL2, index_name: str):
    os.makedirs(settings.faiss_index_dir, exist_ok=True)
    path = os.path.join(settings.faiss_index_dir, f"{index_name}.index")
    faiss.write_index(index, path)
    print(f"FAISS index saved to {path}")

def load_faiss_index(index_name: str) -> faiss.IndexFlatL2:
    path = os.path.join(settings.faiss_index_dir, f"{index_name}.index")
    if not os.path.exists(path):
        raise FileNotFoundError(f"No FAISS index found at {path}")
    index = faiss.read_index(path)
    print(f"FAISS index loaded with {index.ntotal} vectors")
    return index

def search_faiss_index(index: faiss.IndexFlatL2, query_embedding: np.ndarray, top_k: int = 5):
    query = np.array(query_embedding).astype(np.float32).reshape(1, -1)
    distances, indices = index.search(query, top_k)
    return distances[0], indices[0]