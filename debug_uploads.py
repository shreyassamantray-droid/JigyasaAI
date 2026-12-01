import sys
sys.path.insert(0, ".")

from app import create_app
from vector_store.chroma_store import get_uploads_collection

app = create_app()

with app.app_context():
    collection = get_uploads_collection()
    count = collection.count()
    print(f"Total chunks in uploads collection: {count}")

    if count > 0:
        results = collection.query(
            query_texts = ["What is the complement of a set?"],
            n_results   = 5,
            include     = ["documents", "distances", "metadatas"]
        )
        for i, (doc, dist, meta) in enumerate(zip(
            results["documents"][0],
            results["distances"][0],
            results["metadatas"][0]
        )):
            print(f"\n[{i+1}] Distance: {dist:.4f} | Meta: {meta}")
            print(f"     Preview: {doc[:100]}")