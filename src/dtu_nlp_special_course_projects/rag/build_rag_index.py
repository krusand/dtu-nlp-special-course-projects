import json
import pymupdf, pymupdf4llm
import os

def _load_doc(file_input: str | bytes) -> pymupdf.Document:
    if isinstance(file_input, bytes):
        return pymupdf.open(stream=file_input, filetype="pdf")
    return pymupdf.open(file_input)

def chunk_file(file_input: str) -> str:
    with _load_doc(file_input=file_input) as doc:
        txt = pymupdf4llm.to_chunks(doc)
        return txt

def markdown_file(file_input: str) -> str:
    with _load_doc(file_input=file_input) as doc:
        txt = pymupdf4llm.to_markdown(doc)
        return txt

def should_chunk_be_skipped(chunk):
    checks = ["FidD FIA FORMULA 1 WORLD CHAMPIONSHIP"]
    for check in checks:
        if check in chunk.text and chunk.id == 'c0':
            return True
    return False

def save_chunks_to_disk(chunks: list):
    with open('data/rag_docs/chunks.json', 'w') as fp:
        json.dump(chunks, fp)

def build_rag_docs(limit: int = -1):
    pdfs_url = "data/pdfs/"
    pdfs = os.listdir(pdfs_url)

    chunks = []

    limit = len(pdfs) if limit == -1 else limit
    for pdf in pdfs[:limit]:
        chunked = (chunk_file(pdfs_url + pdf))
        for i, chunk in enumerate(chunked.chunks):
            chunk.text = chunk.text.replace("<mark>", "").replace("</mark>", "")
            if should_chunk_be_skipped(chunk): continue
            chunks.append({'doc_id': pdf, 
            'chunk_index': i,
            'text': f"[{pdf}]\n{chunk.text}"})
    save_chunks_to_disk(chunks=chunks)
    
if __name__ == '__main__':
    build_rag_docs()


