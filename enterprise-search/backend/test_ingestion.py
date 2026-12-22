import sys
sys.path.append(".")

from ingestion.loader import load_document
from ingestion.chunker import split_documents
from ingestion.embedder import embed_chunks

# Put any sample PDF or DOCX in your project folder and test
file_path = "Leave-and-Holiday-Policy.pdf"  # change this to your test file

print("Step 1: Loading document...")
docs = load_document(file_path)
print(f"Pages loaded: {len(docs)}")

print("\nStep 2: Splitting into chunks...")
chunks = split_documents(docs)
print(f"Chunks created: {len(chunks)}")
print(f"\nSample chunk:\n{chunks[0].page_content[:200]}")

print("\nStep 3: Generating embeddings...")
texts, embeddings = embed_chunks(chunks)
print(f"Embeddings shape: {embeddings.shape}")
print(f"Each vector dimension: {embeddings.shape[1]}")