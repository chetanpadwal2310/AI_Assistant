from langchain_openai import OpenAIEmbeddings

from app.config import (
    OPENAI_API_KEY1,
    EMBEDDING_MODEL
)

# Initialize embedding model
embeddings = OpenAIEmbeddings(
    model=EMBEDDING_MODEL,
    api_key=OPENAI_API_KEY1,
    base_url="https://api.aicredits.in/v1"
)

def get_embedding_model():
    return embeddings
