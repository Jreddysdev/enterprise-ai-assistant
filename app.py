import json
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field, field_validator
from retrieval import VectorIndex
from generation import generate

app = FastAPI(title="Synthetic document assistant")
seed = json.loads((Path(__file__).parent / "documents/seed.json").read_text())
if os.getenv("RETRIEVAL_MODE") == "neural":
    from neural import NeuralIndex
    index = NeuralIndex(seed)
else:
    index = VectorIndex(seed)
from pdf_ingest import extract_pdf

class Query(BaseModel):
    question: str = Field(min_length=1, max_length=500)

    @field_validator("question")
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError("Question cannot be blank")
        return value.strip()

class Document(BaseModel):
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{0,63}$")
    title: str = Field(min_length=1, max_length=120)
    text: str = Field(min_length=1, max_length=20000)

    @field_validator("title", "text")
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError("Document fields cannot be blank")
        return value.strip()

@app.get("/health")
def health():
    return {"status": "UP"}

@app.post("/documents", status_code=201)
def ingest(document: Document):
    try:
        index.ingest(document.model_dump())
    except ValueError as e:
        raise HTTPException(409, str(e))
    except OverflowError as e:
        raise HTTPException(422, str(e))
    return {"id": document.id, "status": "indexed"}

@app.post("/search")
def search(query: Query):
    return {"matches": index.search(query.question), "method": "neural cosine similarity" if os.getenv("RETRIEVAL_MODE") == "neural" else "tf-idf cosine similarity"}

@app.post("/answer")
def answer(query: Query):
    return generate(query.question, index.search(query.question), index.answer(query.question))

@app.post("/documents/pdf", status_code=201)
def ingest_pdf(id: str = Form(...), title: str = Form(...), file: UploadFile = File(...)):
    try:
        text = extract_pdf(file.file.read(2_000_001))
        document = Document(id=id, title=title, text=text)
    except Exception:
        raise HTTPException(422, "Invalid or unsupported PDF or document metadata")
    return ingest(document)
