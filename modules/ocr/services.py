import os
import uuid
import zipfile
import tempfile
from config import SARVAM_API_KEY, UPLOAD_FOLDER
from database.models import db, UploadedMaterial
from vector_store.chroma_store import get_uploads_collection
from modules.gamification.game_services import award_points


# ============================
# Extract Text via Sarvam Document Intelligence SDK
# ============================

def extract_text_with_sarvam(file_path: str) -> tuple[str, bool]:
    """
    Uses the official sarvamai SDK to run Document Intelligence OCR.
    Flow: create job → upload file → start → wait → download ZIP → extract text
    """
    try:
        from sarvamai import SarvamAI

        client = SarvamAI(api_subscription_key=SARVAM_API_KEY)

        # Step 1 — Create job
        job = client.document_intelligence.create_job(
            language      = "en-IN",
            output_format = "md"
        )
        job_id = job.job_id

        # Step 2 — Upload file
        job.upload_file(file_path)

        # Step 3 — Start job
        job.start()

        # Step 4 — Wait for completion (SDK handles polling)
        status = job.wait_until_complete()

        if status.job_state != "Completed":
            return f"OCR job ended with state: {status.job_state}", False

        # Step 5 — Download output ZIP and extract text
        with tempfile.TemporaryDirectory() as tmp_dir:
            zip_path = os.path.join(tmp_dir, "output.zip")
            job.download_output(zip_path)

            extracted_text = ""
            with zipfile.ZipFile(zip_path, "r") as z:
                for name in z.namelist():
                    if name.endswith(".md") or name.endswith(".html") or name.endswith(".txt"):
                        with z.open(name) as f:
                            extracted_text += f.read().decode("utf-8") + "\n"

        if not extracted_text.strip():
            return "No text found in OCR output.", False

        return extracted_text.strip(), True

    except ImportError:
        return "sarvamai SDK not installed. Run: pip install sarvamai", False
    except Exception as e:
        return f"OCR failed: {str(e)}", False


# ============================
# Index Text into ChromaDB
# ============================

def index_uploaded_text(text: str, user_id: int, material_id: int, subject: str = None):
    """Chunks the extracted text and stores it in ChromaDB's uploads collection."""
    words  = text.split()
    chunks = []
    start  = 0

    while start < len(words):
        end   = start + 100
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start = end - 15

    if not chunks:
        return

    collection = get_uploads_collection()
    ids        = [str(uuid.uuid4()) for _ in chunks]
    metadatas  = [{
        "user_id"    : str(user_id),
        "material_id": str(material_id),
        "subject"    : subject or "general"
    } for _ in chunks]

    collection.add(documents=chunks, metadatas=metadatas, ids=ids)


# ============================
# Main Upload & OCR Service
# ============================

def process_upload(file, user_id: int, subject: str = None) -> tuple[dict, int]:
    """
    1. Saves the file
    2. Runs OCR via Sarvam Document Intelligence
    3. Stores extracted text in database
    4. Indexes text in ChromaDB
    5. Awards points
    """
    from modules.ocr.utils import secure_filename_custom

    filename  = secure_filename_custom(file.filename, user_id)
    file_path = os.path.join(UPLOAD_FOLDER, filename)

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    file.save(file_path)

    # Run OCR
    extracted_text, success = extract_text_with_sarvam(file_path)

    if not success:
        return {"error": extracted_text}, 500

    if len(extracted_text.strip()) < 10:
        return {"error": "Could not extract meaningful text from the file."}, 400

    # Save to database
    material = UploadedMaterial(
        user_id        = user_id,
        filename       = filename,
        extracted_text = extracted_text,
        subject        = subject,
        is_indexed     = False
    )
    db.session.add(material)
    db.session.flush()

    # Index in ChromaDB
    index_uploaded_text(extracted_text, user_id, material.id, subject)
    material.is_indexed = True
    db.session.commit()

    # Award points
    award_points(user_id, action="material_uploaded", points=10)

    return {
        "message"      : "File uploaded and processed successfully.",
        "material_id"  : material.id,
        "filename"     : filename,
        "subject"      : subject,
        "text_preview" : extracted_text[:200] + "..." if len(extracted_text) > 200 else extracted_text,
        "total_chars"  : len(extracted_text),
        "points_earned": 10
    }, 201


# ============================
# Get User's Uploaded Materials
# ============================

def get_user_uploads(user_id: int) -> tuple[dict, int]:
    """Returns all uploaded materials for a user."""
    materials = UploadedMaterial.query.filter_by(user_id=user_id).all()

    return {
        "uploads": [
            {
                "id"          : m.id,
                "filename"    : m.filename,
                "subject"     : m.subject,
                "uploaded_at" : m.uploaded_at.strftime("%d %b %Y, %I:%M %p"),
                "is_indexed"  : m.is_indexed,
                "text_preview": m.extracted_text[:150] + "..." if m.extracted_text and len(m.extracted_text) > 150 else m.extracted_text
            }
            for m in materials
        ],
        "total": len(materials)
    }, 200
