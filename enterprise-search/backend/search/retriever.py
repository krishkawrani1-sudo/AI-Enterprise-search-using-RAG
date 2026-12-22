import os

import numpy as np

from vectorstore.faiss_store import load_faiss_index, search_faiss_index

from vectorstore.mongo_store import get_chunks_by_faiss_indices

from ingestion.embedder import get_embeddings

from config import settings



def get_available_indexes() -> list:

    """Get all saved FAISS index names from disk"""

    index_dir = settings.faiss_index_dir

    if not os.path.exists(index_dir):

        return []

    return [

        f.replace(".index", "")

        for f in os.listdir(index_dir)

        if f.endswith(".index")

    ]



def retrieve_chunks(query: str, user_role: str, top_k: int = 5) -> list:

    """

    1. Embed the query

    2. Search ALL FAISS indexes

    3. Collect top results across all indexes

    4. Filter by RBAC in MongoDB

    5. Return relevant chunks

    """

    # Step 1: Embed the query

    query_embedding = get_embeddings([query])[0]

    query_embedding = np.array(query_embedding).astype(np.float32)



    all_results = []



    # Step 2: Search each FAISS index

    index_names = get_available_indexes()

    if not index_names:

        return []



    for index_name in index_names:

        try:

            index = load_faiss_index(index_name)

            distances, faiss_indices = search_faiss_index(index, query_embedding, top_k=top_k)



            for dist, idx in zip(distances, faiss_indices):

                if idx == -1:  # FAISS returns -1 for empty slots

                    continue

                all_results.append({

                    "index_name": index_name,

                    "faiss_index": int(idx),

                    "distance": float(dist)

                })

        except Exception as e:

            print(f"Error searching index {index_name}: {e}")

            continue



    if not all_results:

        return []



    # Step 3: Sort all results by distance (lower = more similar)

    all_results.sort(key=lambda x: x["distance"])

    top_results = all_results[:top_k]



    # Step 4: Fetch text chunks from MongoDB with RBAC filtering

    faiss_indices_to_fetch = [r["faiss_index"] for r in top_results]

    chunks = get_chunks_by_faiss_indices(faiss_indices_to_fetch, user_role)



    # Step 5: Attach distance score to each chunk

    index_to_distance = {r["faiss_index"]: r["distance"] for r in top_results}

    for chunk in chunks:

        chunk["score"] = index_to_distance.get(chunk["faiss_index"], 999)

        chunk["_id"] = str(chunk["_id"])  # Convert ObjectId to string



    # Sort by score

    chunks.sort(key=lambda x: x["score"])



    return chunks