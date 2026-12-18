# Data Notes

## Sources
- Deep Learning (47 PDFs: lecture slides, exercise sheets, solutions)
- Natural Language Processing with Deep Learning (8 lecture handouts)
- License: NLP slides are CC BY-SA 4.0 (stated on the last slide of each lecture)

## Findings from manual inspection
### Ligatures
- Extracted: `ﬁxed`, `overﬁtting` (single ligature characters ﬁ/ﬂ instead of f+i, f+l)
- Impact: a query like "overfitting" would not match these words
- Fix: Unicode NFKC normalization in `clean_text` (verified: 0 ligatures left)

### Repeated headers/footers
- DL (visual footer, but extracted as 2nd line): `Deep Learning – <page> / <total>`
  e.g. `Deep Learning – 2 / 41`
- NLP (footer):
  - pypdf: `<page> Lecture<N>—<lecture title> TrustHLT—Prof.Dr.IvanHabernal`
    e.g. `2 Lecture3—Backpropagationandbinarytextclassification TrustHLT—Prof.Dr.IvanHabernal`
  - PyMuPDF: split into three lines at the end of the page:
    `<page>` / `Lecture <N> — <lecture title>` / `TrustHLT — Prof. Dr. Ivan Habernal`
- Extraction order ≠ visual order → clean by pattern match anywhere in the page text, not by line position.

### Missing whitespace (NLP slides)
- Extracted (pypdf): `DAG—directedacyclicgraph(notnecessarilyatree!)`
- Expected:  `DAG — directed acyclic graph (not necessarily a tree!)`
- Impact: glued words are unknown tokens for both the embedding model and keyword search,
  so a query like "acyclic graph" may not retrieve this slide.
- PyMuPDF extracts the same page correctly (spaces preserved).

### Formulas
- Extracted: `θ[t+1] ←θ[t] −α∇θRB[t](θ[t])`
- Greek letters and arrows are preserved, but subscripts are merged into the text
  (e.g. `∇θRB[t]`), so formulas are only partly readable.

### Page numbering
- `Backpropagation.pdf` has 42 PDF pages, but the slide footer shows `/41`
  because the title page is not numbered → slide number = PDF page − 1 (seen in DL, not yet verified for all files).
- Decision: cite the PDF page number (1-based) as the source, since it is consistent
  across all files; printed slide numbers may be missing or offset.

### Text per page
- ~50–80 words per slide (rough estimate from a few pages; to be measured in ingest.py)
- Measured over 1156 pages: mean 71 words, median 55 (min 3, max 530)

## Decisions / next steps
- Text extraction → use PyMuPDF instead of pypdf: preserves spaces in NLP slides
  (verified on NLP lecture 3), equal or better on DL slides
- Header/footer → remove with regex matching the patterns above, anywhere in the page text
- Page numbering → store `page = pdf_index + 1` (title page = 1) as citation source
- Chunking → start with 1 page = 1 chunk; store slide title as metadata; measure words/page in ingest.py
- Document types → add `doc_type` field (slide / exercise / solution), derived from the file name
