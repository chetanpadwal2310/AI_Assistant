from app.rag.vector_store import get_vector_store

def retrieve_documents(query, top_k=6):
    
    if not query.strip():
        return []
    
    vector_store = get_vector_store()
    
    # Semantic similarity search
    results = vector_store.similarity_search_with_score(
        query=query,
        k=top_k
    )
    
    retrieve_documents = []
    
    for document, distance in results:
        
        retrieve_documents.append({
            "text": document.page_content,
            
            "metadata": document.metadata,
            
            "distance": float(distance)
        })
    return retrieve_documents