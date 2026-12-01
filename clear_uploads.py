"""
Clears all chunks from the user_uploads ChromaDB collection.
Run this once to reset, then re-upload your files.
"""
import sys
sys.path.insert(0, ".")

from vector_store.chroma_store import get_chroma_client

client = get_chroma_client()

# Delete the entire uploads collection and recreate it fresh
try:
    client.delete_collection("user_uploads")
    print("Deleted user_uploads collection.")
except:
    print("Collection didn't exist.")

# Recreate it empty
client.get_or_create_collection(
    name     = "user_uploads",
    metadata = {"description": "Student uploaded study material"}
)
print("Recreated user_uploads collection fresh.")
print("Done! Now re-upload your files.")
