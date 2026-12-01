import chromadb
from chromadb.config import Settings
from config import CHROMA_DB_PATH


# ============================
# ChromaDB Client (singleton)
# ============================

_client = None

def get_chroma_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    return _client


# ============================
# Collections
# ============================

def get_ncert_collection():
    client = get_chroma_client()
    return client.get_or_create_collection(
        name="ncert_content",
        metadata={"description": "NCERT textbook content for all classes and subjects"}
    )


def get_uploads_collection():
    client = get_chroma_client()
    return client.get_or_create_collection(
        name="user_uploads",
        metadata={"description": "Student uploaded study material"}
    )


# ============================
# Query Helper
# ============================

def query_collection(collection, query_text: str, n_results: int = 5, filters: dict = None) -> list[str]:
    """
    Queries ChromaDB and returns relevant chunks.
    Filters out chunks with distance >= 1.5 (not relevant enough).
    Returns empty list if nothing relevant found.
    """
    query_params = {
        "query_texts": [query_text],
        "n_results"  : n_results,
        "include"    : ["documents", "distances"]
    }

    if filters:
        if len(filters) == 1:
            query_params["where"] = filters
        else:
            query_params["where"] = {"$and": [{k: {"$eq": v}} for k, v in filters.items()]}

    results = collection.query(**query_params)

    if not results["documents"]:
        return []

    chunks    = results["documents"][0]
    distances = results["distances"][0] if results.get("distances") else []

    relevant_chunks = []
    for chunk, distance in zip(chunks, distances):
        if distance < 1.6:
            relevant_chunks.append(chunk)

    return relevant_chunks
