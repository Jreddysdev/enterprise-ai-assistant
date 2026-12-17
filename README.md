# Enterprise AI Assistant

Local document retrieval and question-answering engineering lab using synthetic documents only. No paid model API, AWS account or proprietary data is required.

## Architecture
FastAPI validates and ingests JSON documents, chunks text into overlapping passages, builds normalized sparse TF-IDF embeddings and ranks passages by cosine similarity. The default answer mode extracts supporting sentences and returns numbered citations with document ID, title, chunk, excerpt and similarity. Unknown vocabulary or insufficient retrieval evidence causes abstention. An optional local Ollama adapter generates answers from retrieved passages, with citation-index validation and extractive fallback. Citation-index validation does not guarantee factual entailment; local generation quality and prompt-injection resistance require further evaluation.

React provides question submission, cited answer display, abstention and synthetic document ingestion. Nginx serves the production frontend and proxies API requests.

## Run locally
With Docker Compose:
```bash
docker compose up -d --build
```
Open http://127.0.0.1:8089. The API is at http://127.0.0.1:8000/docs. Try "What token role does Prometheus require?" or "How long are database backups retained?".

Optional local generation, requiring a model download and sufficient local CPU/RAM:
```bash
docker compose --profile local-model up -d ollama
docker compose exec ollama ollama pull qwen2.5:1.5b
ANSWER_MODE=ollama docker compose --profile local-model up -d --build
```
Model weights are downloaded, not sent to a paid API. Default extractive mode requires no model download. Use only trusted local configuration and synthetic documents.

## API contract
GET /health; POST /documents (id, title, text); POST /search and POST /answer (question). Duplicate document IDs return 409; invalid fields return 422. Ingestion is bounded to 100 documents and 20,000 characters per document. The index lives in process memory, so newly ingested documents disappear on restart. Run a single worker. This is a local lab, not a multi-tenant production service; no authentication, persistent vector database, semantic neural embeddings or document file parsing is implemented.

## Validation
```bash
python -m pip install -r requirements-dev.txt
python -m pytest -v
cd frontend
npm install
npm run build
```
CI tests retrieval ranking, citation grounding for extractive answers, abstention, ingestion, invalid inputs and unavailable local model fallback, plus React compilation and Docker proxy smoke checks. The optional generative model is not downloaded or exercised by CI. Results must be verified in GitHub Actions before claiming success. No AWS resources are provisioned.
