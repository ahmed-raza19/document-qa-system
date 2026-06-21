import os
import shutil
import tempfile

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from qa_engine import DocumentQAEngine

app = FastAPI(
    title="Document Question Answering System",
    description="Upload a PDF and ask questions answered via keyword-based retrieval.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory="static"), name="static")

engine = DocumentQAEngine()


class QuestionRequest(BaseModel):
    question: str
    top_k: int = 3


@app.get("/")
def root():
    return FileResponse("templates/index.html")


@app.get("/status")
def status():
    return {
        "status": "ok",
        "document_loaded": engine.is_ready(),
        "document_name": engine.document_name,
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        shutil.copyfileobj(file.file, temp_file)
        temp_path = temp_file.name

    try:
        result = engine.load_pdf(temp_path, document_name=file.filename)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    finally:
        os.remove(temp_path)

    return result


@app.post("/ask")
def ask_question(request: QuestionRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    try:
        return engine.ask(request.question, top_k=request.top_k)
    except RuntimeError as error:
        raise HTTPException(status_code=400, detail=str(error))
