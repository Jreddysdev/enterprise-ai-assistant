FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py retrieval.py generation.py pdf_ingest.py ./
COPY documents ./documents
RUN useradd --system --uid 10001 assistant
USER 10001
EXPOSE 8000
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","8000"]
