# Enterprise AI Assistant

Local document retrieval and question-answering engineering lab using synthetic documents only. No paid model API, AWS account or proprietary data is required.

## Verified results

[Application CI #30](https://github.com/Jreddysdev/enterprise-ai-assistant/actions/runs/50115251727): 15 Python tests, 3 browser tests, React build and Docker smoke test passed. [Local model validation #2](https://github.com/Jreddysdev/enterprise-ai-assistant/actions/runs/50115251934): 5/5 generative answers, Recall@3 and MRR 1.0, expected-source citation rate 100%, mean search + answer 4.642 s, API restart persistence passed. Small synthetic dataset; not a general accuracy benchmark. See [evaluation report](reports/rag-evaluation.md) and [raw evidence](evidence/).

## Architecture
FastAPI validates and ingests JSON documents, chunks text into overlapping passages, builds normalized sparse TF-IDF embeddings and ranks passages by cosine similarity. The default answer mode extracts supporting sentences and returns numbered citations with document ID, title, chunk, excerpt and similarity. Unknown vocabulary or insufficient retrieval evidence causes abstention. An optional local Ollama adapter generates answers from retrieved passages, with citation-index validation and extractive fallback. Citation-index validation does not guarantee factual entailment; local generation quality and prompt-injection resistance require further evaluation.

React provides question submission, cited answer display, abstention and synthetic text/PDF document ingestion. Nginx serves the production frontend and proxies API requests.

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
GET /health; POST /documents (id, title, text); POST /search and POST /answer (question). Duplicate document IDs return 409; invalid fields return 422. Ingestion is bounded to 100 documents and 20,000 characters per document. The index lives in process memory, so newly ingested documents disappear on restart. Run a single worker. This is a local lab, not a multi-tenant production service; no authentication is implemented. The optional neural configuration adds persistent Qdrant storage; the default TF-IDF mode remains in-memory.

## Validation
```bash
python -m pip install -r requirements-dev.txt
python -m pytest -v
cd frontend
npm install
npm run build
```
CI tests retrieval ranking, citation grounding for extractive answers, abstention, ingestion, invalid inputs and unavailable local model fallback, plus React compilation and Docker proxy smoke checks. The default CI does not download a model; a separate manually runnable Local model validation workflow (also triggered by changes to its definition) exercises actual local inference. Results must be verified in GitHub Actions before claiming success. No AWS resources are provisioned.

## Neural retrieval and PDF ingestion
Run docker compose -f compose.yml -f compose.neural.yml up -d --build to enable CPU MiniLM 384-dimensional embeddings and Qdrant cosine search. Model weights download on first startup. The Qdrant volume persists documents across API restarts; deleting volumes deletes the index. Use one API worker. For local generation add --profile local-model, pull qwen2.5:1.5b in the Ollama container, and set ANSWER_MODE=ollama. The manual Local model validation workflow checks actual generation (not fallback) and persistence. No paid APIs are used.

POST /documents/pdf accepts multipart id, title and file. Text PDFs only, 2 MB, 20 pages and 20,000 extracted characters maximum; no OCR or page-level citations. Use synthetic trusted files only. The local lab has no upload sandbox or production authentication.

The evaluation script reports recall@3, reciprocal rank mean, expected-source citation rate, unknown-question abstention and per-case elapsed time on five synthetic questions. Citation presence is not semantic entailment. The optional generation guard blocks a few obvious injection patterns and invalid citation indices; it is not a comprehensive security boundary. Browser tests exercise question answering, text ingestion and PDF upload through the real Docker frontend. Run npm run e2e in frontend after installing Chromium with npx playwright install chromium.
