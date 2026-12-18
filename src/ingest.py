import json
import re
import unicodedata
import hashlib
from pathlib import Path
import pymupdf

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
OUT_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "chunks.jsonl"

def clean_text(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"^Deep Learning – \d+ / \d+$", "", text, flags=re.MULTILINE)
    text = re.sub(
        r"^\d+\nLecture \d+ — .*\nTrustHLT — Prof\. Dr\. Ivan Habernal$",
        "",
        text,
        flags=re.MULTILINE,
    )
    return text.strip()

def get_doc_type(filename):
    name = filename.lower()
    if "solution" in name:
        return "solution"
    if "sheet" in name:
        return "exercise"
    return "slide"

total_files = 0
total_pages = 0

seen_hashes = set()
records = []
for path in sorted(RAW_DIR.rglob("*.pdf")):
    file_hash = hashlib.md5(path.read_bytes()).hexdigest()
    if file_hash in seen_hashes:
        print("SKIP duplicate:", path.name)
        continue
    seen_hashes.add(file_hash)
    course = path.relative_to(RAW_DIR).parts[0]
    doc = pymupdf.open(path)

    for i, page in enumerate(doc):
        text = clean_text(page.get_text())
        if not text:
            continue
        records.append({
            "course": course,
            "file": path.name,
            "page": i + 1,
            "doc_type": get_doc_type(path.name),
            "title": text.split("\n")[0],
            "text": text,
        })

    total_files += 1
    total_pages += len(doc)

print(f"Total: {total_files} files, {total_pages} pages")
print(f"Records: {len(records)}")
with open(OUT_PATH, "w", encoding="utf-8") as f:
    for record in records:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

print(f"Saved to {OUT_PATH}")