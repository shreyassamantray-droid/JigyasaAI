from vector_store.chroma_store import get_ncert_collection, get_uploads_collection, query_collection


# ============================
# Retrieve from NCERT Content
# ============================

def retrieve_from_ncert(question: str, filters: dict = None, n_results: int = 5) -> list[str]:
    """
    Searches ChromaDB's NCERT collection for chunks
    most relevant to the student's question.

    Args:
        question  : The student's question
        filters   : Optional e.g. {"subject": "Science"} or {"class_level": "10"}
        n_results : How many chunks to retrieve

    Returns:
        List of relevant NCERT text chunks
    """
    collection = get_ncert_collection()
    chunks     = query_collection(collection, question, n_results=n_results, filters=filters)
    return chunks


# ============================
# Retrieve from User Uploads
# ============================

def retrieve_from_uploads(question: str, user_id: int, n_results: int = 5) -> list[str]:
    """
    Searches ChromaDB's user uploads collection for chunks
    relevant to the student's question, filtered by their user_id.

    Args:
        question  : The student's question
        user_id   : Only search this student's uploads
        n_results : How many chunks to retrieve

    Returns:
        List of relevant uploaded material chunks
    """
    collection = get_uploads_collection()
    filters    = {"user_id": str(user_id)}
    chunks     = query_collection(collection, question, n_results=n_results, filters=filters)
    return chunks


# ============================
# Smart Retriever
# (Decides which collection to search)
# ============================

def retrieve(question: str, source: str, user_id: int = None,
             subject: str = None, class_level: str = None) -> list[str]:
    """
    Main retriever function. Decides where to search based on source.

    Args:
        question    : The student's question
        source      : "ncert" or "uploads"
        user_id     : Required if source is "uploads"
        subject     : Optional filter for NCERT search
        class_level : Optional filter for NCERT search

    Returns:
        List of relevant text chunks
    """
    if source in ("uploads", "upload"):
        if not user_id:
            return []
        return retrieve_from_uploads(question, user_id, n_results=3)

    # Default — search NCERT content
    
    def retrieve_with_chapter(question: str, subject: str, class_level: str, 
                              chapter: str, n_results: int = 5) -> list[str]:
        filters = {}
        if subject:
            filters["subject"] = subject
        if class_level:
            filters["class_level"] = class_level
        if chapter:
            filters["chapter"] = str(chapter)

        collection = get_ncert_collection()
        return query_collection(collection, question, n_results=n_results, filters=filters)