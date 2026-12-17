"""Local TF-IDF vector retrieval; no external model or API."""
import re
import math
from collections import Counter
from threading import RLock

STOP = set("a an the is are of to for and or in on what which how does do should can i we be with when".split())

def terms(text):
    return [word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP]

class VectorIndex:
    def __init__(self, documents):
        self.lock = RLock()
        self.documents = {doc["id"]: doc for doc in documents}
        self.rebuild()

    def rebuild(self):
        self.chunks = []
        for doc in self.documents.values():
            words = doc["text"].split()
            for start in range(0, len(words), 100):
                self.chunks.append({"source": doc["id"], "title": doc["title"],
                    "chunk": start // 100 + 1, "excerpt": " ".join(words[start:start + 120])})
        counts = [Counter(terms(c["title"] + " " + c["excerpt"])) for c in self.chunks]
        df = Counter(word for count in counts for word in count)
        self.idf = {word: math.log((1 + len(counts)) / (1 + freq)) + 1 for word, freq in df.items()}
        self.vectors = [self.embed(count) for count in counts]

    def embed(self, count):
        vector = {word: (1 + math.log(n)) * self.idf[word] for word, n in count.items() if word in self.idf}
        norm = math.sqrt(sum(v*v for v in vector.values()))
        return {word: v/norm for word, v in vector.items()} if norm else {}

    def ingest(self, doc):
        with self.lock:
            if doc["id"] in self.documents:
                raise ValueError("Document ID already exists")
            if len(self.documents) >= 100:
                raise OverflowError("Local document limit reached")
            self.documents[doc["id"]] = doc
            self.rebuild()

    def search(self, question, limit=3):
        with self.lock:
            q = self.embed(Counter(terms(question)))
            ranked = []
            for chunk, vector in zip(self.chunks, self.vectors):
                score = sum(weight * vector.get(word, 0) for word, weight in q.items())
                if score >= 0.12:
                    ranked.append({**chunk, "score": round(score, 5)})
            return sorted(ranked, key=lambda c: (-c["score"], c["source"], c["chunk"]))[:limit]

    def answer(self, question):
        matches = self.search(question)
        if not matches:
            return {"answer": "No sufficiently relevant source was found in the local documents.", "citations": [], "abstained": True, "method": "extractive"}
        q = set(terms(question))
        candidates = []
        for match in matches:
            for sentence in re.split(r"(?<=[.!?])\s+", match["excerpt"]):
                overlap = len(q & set(terms(sentence)))
                if overlap:
                    candidates.append((overlap, match, sentence))
        candidates.sort(key=lambda item: -item[0])
        if not candidates:
            return {"answer": "No supporting passage was found.", "citations": [], "abstained": True, "method": "extractive"}
        citations, answer = [], []
        for _, match, sentence in candidates[:2]:
            citation = next((i+1 for i,c in enumerate(citations) if c["source"] == match["source"] and c["chunk"] == match["chunk"]), None)
            if citation is None:
                citations.append(match)
                citation = len(citations)
            answer.append(f"{sentence} [{citation}]")
        return {"answer": " ".join(answer), "citations": citations, "abstained": False, "method": "extractive"}
