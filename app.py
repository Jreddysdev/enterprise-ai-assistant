from fastapi import FastAPI
from pydantic import BaseModel, Field
import re

app = FastAPI(title="Synthetic document retrieval lab")
DOCUMENTS = {
    "verification": "Synthetic requests must use a DEMO reference and indicate document presence.",
    "incident": "Check service health, inspect error metrics, and record incident findings.",
    "deployment": "Validate manifests and test the service before a rolling deployment.",
}

class Query(BaseModel):
    question: str = Field(min_length=1, max_length=500)

def retrieve(question: str):
    terms = set(re.findall(r"\w+", question.lower()))
    scores = [(len(terms & set(re.findall(r"\w+", text.lower()))), key, text)
              for key, text in DOCUMENTS.items()]
    return [{"source": key, "excerpt": text, "score": score}
            for score, key, text in sorted(scores, reverse=True) if score > 0][:2]

@app.post("/search")
def search(query: Query):
    return {"matches": retrieve(query.question), "method": "lexical baseline"}
