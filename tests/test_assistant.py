import json
from pathlib import Path
import re
import pytest
from fastapi.testclient import TestClient
from retrieval import VectorIndex
import app as service

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(service, "index", VectorIndex(json.loads(Path("documents/seed.json").read_text())))
    monkeypatch.setenv("ANSWER_MODE", "extractive")
    return TestClient(service.app)

@pytest.mark.parametrize("question,source", [
    ("What token role does Prometheus require?", "monitoring"),
    ("How long are database backups retained?", "backup"),
    ("What happens for conflicting verification submissions?", "verification"),
    ("What should I validate before rolling deployment?", "deployment"),
    ("How do I close an incident?", "incident"),
])
def test_retrieval_and_citations(client, question, source):
    matches = client.post("/search", json={"question":question}).json()["matches"]
    assert matches[0]["source"] == source
    result = client.post("/answer", json={"question":question}).json()
    assert not result["abstained"]
    assert source in [c["source"] for c in result["citations"]]
    for sentence, citation in re.findall(r"([^\[\]]+)\s*\[(\d+)\]", result["answer"]):
        assert sentence.strip() in result["citations"][int(citation)-1]["excerpt"]

def test_unknown(client):
    assert client.post("/answer", json={"question":"Quantum entanglement photons"}).json()["abstained"]

def test_ingest(client):
    doc = {"id":"travel","title":"Synthetic travel policy","text":"Travel reimbursement ceiling is 42 credits."}
    assert client.post("/documents",json=doc).status_code == 201
    assert client.post("/documents",json=doc).status_code == 409
    assert client.post("/search",json={"question":"Travel reimbursement ceiling"}).json()["matches"][0]["source"] == "travel"

@pytest.mark.parametrize("question", ["", "  ", "x"*501])
def test_invalid(client, question):
    assert client.post("/answer",json={"question":question}).status_code == 422

def test_local_generation_unavailable(client,monkeypatch):
    monkeypatch.setenv("ANSWER_MODE","ollama")
    monkeypatch.setenv("OLLAMA_URL","http://127.0.0.1:1")
    result=client.post("/answer",json={"question":"Prometheus token role"}).json()
    assert result["method"] == "extractive"
    assert result["generation_fallback"]
