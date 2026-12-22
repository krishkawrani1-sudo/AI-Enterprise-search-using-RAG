import sys
sys.path.append(".")
import numpy as np

from ingestion.loader import load_document
from ingestion.chunker import split_documents
from ingestion.embedder import embed_chunks
from vectorstore.faiss_store import create_faiss_index, save_faiss_index, load_faiss_index, search_faiss_index
from vectorstore.mongo_store import store_chunks, get_chunks_by_faiss_indices

# --- Step 1: Load, chunk, embed ---
file_path = r"D:\AI\CP\enterprise-search\backend\Leave-and-Holiday-Policy.pdf"  # your PDF path
role = "hr"          # assign role to this document
doc_name = "leave_policy"

print("Step 1: Loading and chunking document...")
docs = load_document(file_path)
chunks = split_documents(docs)

print("Step 2: Embedding chunks...")
texts, embeddings = embed_chunks(chunks)
embeddings = np.array(embeddings).astype(np.float32)

# --- Step 2: Store in FAISS ---
print("Step 3: Creating FAISS index...")
index = create_faiss_index(embeddings)
save_faiss_index(index, doc_name)

# --- Step 3: Store in MongoDB ---
print("Step 4: Storing chunks in MongoDB...")
faiss_indices = list(range(len(texts)))  # 0, 1, 2, ... 22
store_chunks(texts, faiss_indices, role, doc_name)

# --- Step 4: Test search ---
print("\nStep 5: Testing search...")
index = load_faiss_index(doc_name)

# Simulate a query embedding (same model)
from ingestion.embedder import get_embeddings
query = "how many days of leave do employees get?"
query_embedding = get_embeddings([query])[0]

distances, indices = search_faiss_index(index, query_embedding, top_k=3)
print(f"Top matching FAISS indices: {indices}")

# --- Step 5: RBAC fetch from MongoDB ---
print("\nStep 6: Fetching chunks with RBAC (user role = hr)...")
results = get_chunks_by_faiss_indices(indices, user_role="hr")

for i, chunk in enumerate(results):
    print(f"\n--- Result {i+1} ---")
    print(f"Document: {chunk['document_name']}")
    print(f"Role required: {chunk['role']}")
    print(f"Text: {chunk['text'][:200]}")