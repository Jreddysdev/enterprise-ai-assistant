import os
import uuid
from threading import RLock
from qdrant_client import QdrantClient, models
from retrieval import VectorIndex

class NeuralIndex:
    def __init__(self, documents):
        from sentence_transformers import SentenceTransformer
        self.lock = RLock()
        self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
        self.client = QdrantClient(url=os.environ["QDRANT_URL"], timeout=30)
        self.collection = "assistant_minilm_v1"
        if not self.client.collection_exists(self.collection):
            self.client.create_collection(self.collection, vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE))
        for doc in documents:
            if not self.exists(doc["id"]):
                self.ingest(doc)

    def exists(self, source):
        return bool(self.client.scroll(self.collection, scroll_filter=models.Filter(must=[models.FieldCondition(key="source", match=models.MatchValue(value=source))]), limit=1)[0])

    def ingest(self, doc):
        with self.lock:
            if self.exists(doc["id"]):
                raise ValueError("Document ID already exists")
            rows, offset = self.client.scroll(self.collection, limit=100, with_payload=True)
            sources = {p.payload["source"] for p in rows}
            while offset is not None and len(sources) < 100:
                rows, offset = self.client.scroll(self.collection, limit=100, offset=offset, with_payload=True)
                sources.update(p.payload["source"] for p in rows)
            if len(sources) >= 100:
                raise OverflowError("Local document limit reached")
            chunks = VectorIndex([doc]).chunks
            vectors = self.model.encode([c["title"]+" "+c["excerpt"] for c in chunks], normalize_embeddings=True)
            self.client.upsert(self.collection, points=[models.PointStruct(id=str(uuid.uuid5(uuid.NAMESPACE_URL, c["source"]+":"+str(c["chunk"]))), vector=v.tolist(), payload=c) for c,v in zip(chunks,vectors)], wait=True)

    def search(self, question, limit=3):
        vector = self.model.encode(question, normalize_embeddings=True).tolist()
        hits = self.client.query_points(self.collection, query=vector, limit=limit, score_threshold=0.35).points
        return [{**p.payload,"score":round(p.score,5)} for p in hits]

    answer = VectorIndex.answer
