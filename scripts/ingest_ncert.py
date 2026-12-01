"""
============================
Jigyasa AI — NCERT Ingestion Script
============================

Run this script ONCE to load all NCERT PDFs into ChromaDB.

How to use:
1. Place your NCERT PDFs inside the ncert_data/ folder
2. Name them clearly, e.g:
       class_10_science.pdf
       class_10_mathematics.pdf
       class_9_history.pdf
3. Run: python scripts/ingest_ncert.py

The script will:
- Read each PDF
- Extract all text
- Split into chunks
- Store in ChromaDB with metadata

After this runs, your RAG pipeline is ready.
"""

import os
import re
import sys
import uuid
import PyPDF2

# Add project root to path so imports work
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vector_store.chroma_store import get_ncert_collection

# ============================
# Configuration
# ============================

NCERT_DATA_FOLDER = "ncert_data"
CHUNK_SIZE        = 500    # words per chunk
CHUNK_OVERLAP     = 50     # overlapping words between chunks (keeps context)


# ============================
# PDF Text Extraction
# ============================

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extracts all text from a PDF file."""
    text = ""
    try:
        from pypdf import PdfReader
        reader = PdfReader(pdf_path)
        for i, page in enumerate(reader.pages):
            try:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            except Exception as e:
                print(f"  ⚠ Skipping page {i+1}: {e}")
                continue
    except Exception as e:
        print(f"  ⚠ Error reading {pdf_path}: {e}")
    return text.strip()


# ============================
# Text Chunking
# ============================

def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """
    Splits text into overlapping chunks of roughly chunk_size words.
    Overlap ensures context isn't lost at chunk boundaries.
    """
    words  = text.split()
    chunks = []
    start  = 0

    while start < len(words):
        end   = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start = end - overlap  # step back by overlap for continuity

    return chunks


# ============================
# Parse Filename for Metadata
# ============================

def parse_filename(filename: str) -> dict:
    """
    Extracts class, subject and chapter from filename.

    Expected formats:
        class_7_science_ch6.pdf      → class=7, subject=Science, chapter=6
        class_10_mathematics_ch3.pdf → class=10, subject=Mathematics, chapter=3
        class_9_history_ch1.pdf      → class=9, subject=History, chapter=1

    If the filename doesn't match, defaults are used.
    """
    name  = filename.replace(".pdf", "").lower()
    parts = name.split("_")

    class_level = "unknown"
    subject     = "unknown"
    chapter     = "unknown"

    try:
        if parts[0] == "class" and len(parts) >= 3:
            class_level = parts[1]

            # Find chapter part — looks for "ch<number>" at the end
            chapter_part = None
            subject_parts = []

            for part in parts[2:]:
                if part.startswith("ch") and part[2:].isdigit():
                    chapter_part = part[2:]  # extract number from "ch6"
                else:
                    subject_parts.append(part)

            subject = " ".join(subject_parts).title()
            # Normalize: strip "Answers", "Part1", "Part2" from subject name
            import re
            subject = re.sub(r'\s*(Answers?|Part\s*\d+)\s*', '', subject, flags=re.IGNORECASE).strip()
            # Normalize subject names
            subject_map = {
                "Maths"  : "Mathematics",
                "Physics": "Physics",
                "Chem"   : "Chemistry",
                "Bio"    : "Biology",
            }
            subject = subject_map.get(subject, subject)
            chapter = chapter_part if chapter_part else "unknown"

    except Exception:
        pass

    return {
        "class_level": class_level,
        "subject"    : subject,
        "chapter"    : chapter,
        "filename"   : filename
    }


# ============================
# Ingest a Single PDF
# ============================

def ingest_pdf(pdf_path: str, collection):
    """
    Reads a PDF, chunks it, and stores chunks in ChromaDB.
    """
    filename = os.path.basename(pdf_path)
    metadata = parse_filename(filename)

    print(f"\n📄 Processing: {filename}")
    print(f"   Class: {metadata['class_level']} | Subject: {metadata['subject']} | Chapter: {metadata['chapter']}")

    # Extract text
    text = extract_text_from_pdf(pdf_path)
    if not text:
        print(f"   ⚠ No text extracted. Skipping.")
        return 0

    print(f"   ✓ Extracted {len(text.split())} words")

    # Chunk text
    chunks = chunk_text(text)
    print(f"   ✓ Split into {len(chunks)} chunks")

    # Store in ChromaDB
    ids       = [str(uuid.uuid4()) for _ in chunks]
    metadatas = [metadata for _ in chunks]

    collection.add(
        documents = chunks,
        metadatas = metadatas,
        ids       = ids
    )

    print(f"   ✓ Stored in ChromaDB")
    return len(chunks)


# ============================
# Main Ingestion Runner
# ============================

def run_ingestion():
    """
    Scans ncert_data/ folder and ingests all PDFs.
    """
    print("\n============================")
    print("  Jigyasa AI — NCERT Ingestion")
    print("============================\n")

    # Check folder exists
    if not os.path.exists(NCERT_DATA_FOLDER):
        print(f"❌ Folder '{NCERT_DATA_FOLDER}' not found.")
        print(f"   Create it and add your NCERT PDFs inside.")
        return

    # Find all PDFs
    pdf_files = [f for f in os.listdir(NCERT_DATA_FOLDER) if f.endswith(".pdf")]

    if not pdf_files:
        print(f"❌ No PDF files found in '{NCERT_DATA_FOLDER}/'")
        print(f"   Add NCERT PDFs named like: class_10_science.pdf")
        return

    print(f"📚 Found {len(pdf_files)} PDF(s) to process\n")

    # Get ChromaDB collection
    collection   = get_ncert_collection()
    total_chunks = 0

    # Ingest each PDF
    for pdf_file in pdf_files:
        pdf_path     = os.path.join(NCERT_DATA_FOLDER, pdf_file)
        chunks_added = ingest_pdf(pdf_path, collection)
        total_chunks += chunks_added

    # Summary
    print(f"\n============================")
    print(f"✅ Ingestion complete!")
    print(f"   PDFs processed : {len(pdf_files)}")
    print(f"   Total chunks   : {total_chunks}")
    print(f"   Stored in      : vector_store/chroma_db/")
    print(f"============================\n")


if __name__ == "__main__":
    run_ingestion()
