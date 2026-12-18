import hashlib
from pathlib import Path
import pymupdf

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

total_files = 0
total_pages = 0

seen_hashes = set()
for path in sorted(RAW_DIR.rglob("*.pdf")):
    file_hash = hashlib.md5(path.read_bytes()).hexdigest()
    if file_hash in seen_hashes:
        print("SKIP duplicate:", path.name)
        continue
    seen_hashes.add(file_hash)
    course = path.relative_to(RAW_DIR).parts[0]
    doc = pymupdf.open(path)
    print(course, path.name, len(doc))
    total_files += 1
    total_pages += len(doc)

print(f"Total: {total_files} files, {total_pages} pages")