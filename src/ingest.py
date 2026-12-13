from pathlib import Path

import pymupdf

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

total_files = 0
total_pages = 0

for path in RAW_DIR.rglob("*.pdf"):
    course = path.relative_to(RAW_DIR).parts[0]
    doc = pymupdf.open(path)
    print(course, path.name, len(doc))
    total_files += 1
    total_pages += len(doc)

print(f"Total: {total_files} files, {total_pages} pages")