from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_documents(documents):
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        # overlap=150,
        length_function=len,
        add_start_index=True
    )
    
    chunks = text_splitter.split_documents(
        documents
    )
    
    # Add a unique chunk index per source page
    page_chunk_counts = {}
    
    for chunk in chunks:
        metadata = chunk.metadata
        
        page_key = (
            metadata.get("source", ""),
            metadata.get("page", 0)
        )
        
        chunk_index = page_chunk_counts.get(
            page_key,
            0
        )
        
        metadata["chunk"] = chunk_index
        
        page_chunk_counts[page_key] = chunk_index + 1
    
    print(f"Created {len(chunks)} chunks")
    
    return chunks