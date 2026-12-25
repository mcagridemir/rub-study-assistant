import sys
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "data" / "chroma"
MODEL_NAME = "all-MiniLM-L6-v2"
COLLECTION = "slides"

model = SentenceTransformer(MODEL_NAME)
client = chromadb.PersistentClient(path=str(DB_DIR))
collection = client.get_collection(COLLECTION)

def search(query, k=5):
    query_emb = model.encode([query]).tolist()
    return collection.query(query_embeddings=query_emb, n_results=k)

if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or "How does backpropagation compute gradients?"
    results = search(query)
    print(f"Query: {query}\n")
    for meta, dist in zip(results["metadatas"][0], results["distances"][0]):
        score = 1 - dist
        print(f"{score:.2f} [{meta['course']}] {meta['file']} p.{meta['page']} - {meta['title']}")