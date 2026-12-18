import os
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from rag import DocumentStore, extract_text

load_dotenv()
DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
store = DocumentStore(DATA_DIR)

app = FastAPI(title="StudyMate RAG API", version="1.0.0", description="A small document question-answering API using Groq.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)

class AskResponse(BaseModel):
    answer: str
    sources: list

@app.get("/")
def root():
    return {"message": "StudyMate AI API", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok", "groq_api_key_set": bool(os.getenv("GROQ_API_KEY"))}

@app.get("/documents")
def list_documents():
    return {"documents": store.list_documents()}

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    filename = Path(file.filename or "upload").name
    suffix = Path(filename).suffix.lower()
    if suffix not in {".pdf", ".txt", ".md"}:
        raise HTTPException(status_code=400, detail="Only PDF, TXT, and MD files are supported.")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File is too large. Maximum size is 10 MB.")
    try:
        text = extract_text(filename, content)
        if not text.strip():
            raise HTTPException(status_code=400, detail="No readable text found in this file.")
        store.add_document(filename, text)
        return {"message": "Document added", "filename": filename, "characters": len(text)}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read document: {exc}")

@app.delete("/documents/{filename}")
def delete_document(filename: str):
    if not store.delete_document(filename):
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"message": "Document deleted", "filename": filename}

@app.post("/ask", response_model=AskResponse)
def ask_question(payload: AskRequest):
    if not store.has_documents():
        raise HTTPException(status_code=400, detail="Upload at least one document before asking a question.")
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="GROQ_API_KEY is not configured on the backend.")
    chunks = store.retrieve(payload.question, top_k=4)
    if not chunks:
        raise HTTPException(status_code=404, detail="No relevant text found in uploaded documents.")
    context = "\n\n".join(f"[Source: {c['filename']}]\n{c['text']}" for c in chunks)
    try:
        from groq import Groq
        client = Groq(api_key=api_key)
        completion = client.chat.completions.create(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            temperature=0.2,
            max_tokens=700,
            messages=[
                {"role": "system", "content": "You are StudyMate, a helpful study assistant. Answer using only the provided context. If the answer is not in the context, say you cannot find it in the uploaded notes. Keep the answer clear and student-friendly."},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {payload.question}"},
            ],
        )
        answer = completion.choices[0].message.content or "No answer generated."
        sources = [{"filename": c["filename"], "preview": c["text"][:220].replace("\n", " ")} for c in chunks]
        return AskResponse(answer=answer, sources=sources)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Groq request failed: {exc}")
