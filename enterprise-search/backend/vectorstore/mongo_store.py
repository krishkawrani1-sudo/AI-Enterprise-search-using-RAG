from pymongo import MongoClient
from config import settings

client = MongoClient(settings.mongo_uri)
db = client[settings.mongo_db_name]
chunks_collection = db["chunks"]
users_collection = db["users"]

def store_chunks(texts: list, faiss_indices: list, role: str, document_name: str):
    # Remove old chunks for this document first (for re-uploads)
    chunks_collection.delete_many({"document_name": document_name})

    documents = []
    for i, (text, faiss_index) in enumerate(zip(texts, faiss_indices)):
        documents.append({
            "text": text,
            "faiss_index": faiss_index,
            "role": role,
            "document_name": document_name,
            "chunk_number": i
        })

    result = chunks_collection.insert_many(documents)
    print(f"Stored {len(result.inserted_ids)} chunks in MongoDB")
    return result.inserted_ids

def get_chunks_by_faiss_indices(faiss_indices: list, user_role: str) -> list:
    role_access = {
        "employee": ["employee"],
        "hr":       ["employee", "hr"],
        "admin":    ["employee", "hr", "admin"]
    }
    allowed_roles = role_access.get(user_role, [])

    chunks = chunks_collection.find({
        "faiss_index": {"$in": [int(i) for i in faiss_indices]},
        "role": {"$in": allowed_roles}
    })
    return list(chunks)

def get_all_documents() -> list:
    docs = chunks_collection.distinct("document_name")
    return docs

def delete_chunks_by_document(document_name: str):
    result = chunks_collection.delete_many({"document_name": document_name})
    print(f"Deleted {result.deleted_count} chunks for: {document_name}")

def get_document_info() -> list:
    pipeline = [
        {"$group": {
            "_id": "$document_name",
            "role": {"$first": "$role"},
            "chunk_count": {"$sum": 1}
        }}
    ]
    return list(chunks_collection.aggregate(pipeline))