import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_API_KEY1 = os.getenv("OPENAI_API_KEY1")



LLM_MODEL = "gpt-4o-mini"


# Embedding model
EMBEDDING_MODEL = "text-embedding-3-small"

# ChromaDB configuration
CHROMA_DIR = "./data/chroma"

COLLECTION_NAME = "ai_assistant_knowledge"

APP_NAME = "Intelligent AI Assistant"
