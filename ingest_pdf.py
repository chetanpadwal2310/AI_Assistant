import hashlib
import sys
from pathlib import Path

from app.rag.document_loader import load_pdf
from app.rag.text_splitter import split_documents
from app.rag.vector_store import store_documents

def ingest_pdf(file_path):
    file_path = str(Path(file_path).resolve())
    print("\nSTEP 1: Loading PDF")
    
    documents = load_pdf(file_path)
    
    print(f"Loaded {len(documents)} pages")
    
    print("\nSTEP 2: Splitting PDF")
    
    chunks = split_documents(documents)
    
    print(f"Generated {len(chunks)} chunks")
    
    print("\nSTEP 3: Generating stable IDs")
    
    ids = []
    
    for chunk in chunks:
        
        identity = (
            chunk.metadata.get("source", "")
            + str(chunk.metadata.get("page", ""))
            + str(chunk.metadata.get("chunk", ""))
            + chunk.page_content
        )
        
        chunk_id = hashlib.sha256(
            identity.encode("utf-8")
        ).hexdigest()
        
        ids.append(chunk_id)
    
    print("\nSTEP 4: Storing in ChromaDB")
    
    batch_size = 100
    
    for start in range(0, len(chunks), batch_size):
        
        batch_chunks = chunks[start:start + batch_size]
        batch_ids = ids[start:start + batch_size]
        
        store_documents(
            documents=batch_chunks,
            ids=batch_ids
        )
    print("\nPDF ingestion completed!")
    
if __name__ == "__main__":
    if len(sys.argv) != 2:
        
        print(
            "Usage: python ingest_pdf.py path/to/file.pdf"
        )
        
        sys.exit(1)
        
    ingest_pdf(sys.argv[1])