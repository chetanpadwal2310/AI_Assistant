from pathlib import Path
from langchain_chroma import Chroma

from app.config import (
    CHROMA_DIR,
    COLLECTION_NAME
)

from app.rag.embeddings import get_embedding_model

# First ensure that ChromaDB directory exists
Path(CHROMA_DIR).mkdir(
    parents=True,
    exist_ok=True
)

# Initialize embedding model
embedding_model = get_embedding_model()

# Initialize persistant ChromaDB vector store
vector_store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=embedding_model,
    persist_directory=CHROMA_DIR
)

def get_vector_store():
    
    return vector_store

def store_documents(documents, ids):
    if not documents:
        return
    
    if len(documents) != len(ids):
        raise ValueError(
            "Number of documents and IDs must match"
        )
    
    vector_store.add_documents(
        documents=documents,
        ids=ids
    )
    
    print(
        f"Successfully stored {len(documents)} chunks"
    )
# In app/rag/vector_store.py
def reset_vector_store():
    vector_store = get_vector_store()
    # Delete all existing documents in the collection for a clean session
    existing = vector_store.get()
    if existing and existing.get("ids"):
        vector_store.delete(ids=existing["ids"])