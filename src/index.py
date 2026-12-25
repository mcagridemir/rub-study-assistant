import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_PATH = ROOT / "data" / "processed" / "chunks.jsonl"
DB_DIR = ROOT / "data" / "chroma"
MODEL_NAME = "all-MiniLM-L6-v2"
COLLECTION = "slides"

# 1) Read chunks
with open(CHUNKS_PATH, encoding="utf-8") as f:
    records = [json.loads(line) for line in f]
print(f"Loaded {len(records)} chunks")

# 2) Turn into vectors
model = SentenceTransformer(MODEL_NAME)
texts = [r["text"] for r in records]
embeddings = model.encode(texts, show_progress_bar=True)

# 3) Save to Chroma
client = chromadb.PersistentClient(path=str(DB_DIR))
try:
    client.delete_collection(COLLECTION)
except Exception:
    pass
collection = client.create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})

ids = [f"{r['course']}/{r['file']}#p{r['page']}" for r in records]
metadatas = [
    {k: r[k] for k in ("course", "file","page", "doc_type", "title")}
    for r in records
]
collection.add(
    ids=ids,
    embeddings=embeddings.tolist(),
    documents=texts,
    metadatas=metadatas,
)
print(f"Indexed {collection.count()} chunks into {DB_DIR}")