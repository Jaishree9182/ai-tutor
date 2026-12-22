import httpx
import os
import uuid
import numpy as np

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.config import DATA_DIR, MAX_PDF_MB
from app.extract import extract_pdf_text
from app.chunker import create_chunks
from app.embeddings import create_embedding
from app.store import save_chunks, save_embeddings
from app.tutor import answer_question
from app.image_retrieval import load_image_metadata

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse




app = FastAPI(title="AI Tutor API")



app.mount("/static", StaticFiles(directory="static"), name="static")



@app.get("/app")
def frontend():
    return FileResponse("static/index.html")


class ChatRequest(BaseModel):
    topicId: str
    question: str


@app.get("/")
def home():
    return {"message": "AI Tutor API is running"}


# 1. Upload PDF
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    # Check file extension
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF file.")

    # Read and validate file size
    content = await file.read(MAX_PDF_MB * 1024 * 1024 + 1)

    if len(content) > MAX_PDF_MB * 1024 * 1024:
        raise HTTPException(413, "PDF exceeds the size limit.")

    # Check PDF signature
    if not content.startswith(b"%PDF-"):
        raise HTTPException(400, "Invalid PDF file.")

    topic_id = str(uuid.uuid4())

    topic_dir = os.path.join(DATA_DIR, topic_id)
    os.makedirs(topic_dir, exist_ok=True)

    pdf_path = os.path.join(topic_dir, "chapter.pdf")

    with open(pdf_path, "wb") as pdf_file:
        pdf_file.write(content)

    # Extract text
    pages = extract_pdf_text(pdf_path)

    if not pages:
        raise HTTPException(
            422,
            "No extractable text found. This may be a scanned PDF."
        )

    # Create chunks
    chunks = create_chunks(pages)

    if not chunks:
        raise HTTPException(422, "Could not create text chunks.")

    # Generate embeddings
    embeddings = []

    for chunk in chunks:
        embedding = await create_embedding(chunk["text"])
        embeddings.append(embedding)

    # Save chunks and embeddings
    save_chunks(topic_id, chunks)
    save_embeddings(topic_id, embeddings)

    return {
        "message": "PDF uploaded successfully",
        "topicId": topic_id,
        "totalPages": len(pages),
        "totalChunks": len(chunks)
    }


# 2. Chat
@app.post("/chat")
async def chat(request: ChatRequest):

    topic_dir = os.path.join(DATA_DIR, request.topicId)

    if not os.path.isdir(topic_dir):
        raise HTTPException(404, "Uploaded chapter not found.")

    if not request.question.strip():
        raise HTTPException(422, "Question cannot be empty.")

    try:
        result = await answer_question(
            topic_id=request.topicId,
            question=request.question
        )
    except httpx.ConnectError as exc:
        raise HTTPException(
            status_code=503,
            detail="Ollama is unavailable. Please start Ollama and try again."
        ) from exc
    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=503,
            detail="Ollama took too long to respond. Please try again."
        ) from exc

    return result



# 3. Get image metadata
@app.get("/images/{topic_id}")
def get_images(topic_id: str):

    topic_dir = os.path.join(DATA_DIR, topic_id)

    if not os.path.isdir(topic_dir):
        raise HTTPException(404, "Uploaded chapter not found.")

    return {"images": load_image_metadata()}
