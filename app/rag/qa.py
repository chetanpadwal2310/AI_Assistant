from langchain_openai import ChatOpenAI

from langchain_core.prompts import ChatPromptTemplate

from langchain_core.output_parsers import StrOutputParser

from app.config import (
    OPENAI_API_KEY,
    LLM_MODEL
)

from app.rag.retriever import retrieve_documents

# Initialize the LLM
llm = ChatOpenAI(
    model=LLM_MODEL,
    api_key=OPENAI_API_KEY,
    temperature=0,
    base_url="https://api.aicredits.in/v1"
)

# Create the RAG prompt
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a helpful AI assistant.
        
        Answer the user's question using the 
        supplied document context.
        
        Rules:
        1. Use the retrieved context as your source.
        2. Do not invent information.
        3. If the answer is unavailable in the
           context, clearly say so.
        4. Mention document filenames and page
           numbers when relevant.

        Document Context:
        {context}
        """
    ),
    (
        "human",
        "{question}"
    )
])

# Create Langchain chain
rag_chain = prompt | llm | StrOutputParser()

def answer_with_rag(question):
    print("\nRAG FUNCTION STARTED!")
    # Step1: Retrieve relevant documents
    documents = retrieve_documents(
        query=question,
        top_k=6
    )
    
    print("Retrieved documents:", len(documents))

    for doc in documents:
        print("Source:", doc["metadata"])
        print("Content:", doc["text"][:300])
    
    
    if not documents:
        return {
            "answer": "No relevant documents found.",
            "sources": []
        }
    # Step2: Prepare document context
    context_parts = []
    
    sources = []
    
    for document in documents:
        metadata = document["metadata"]
        source = metadata.get("source", "Unknown")
        page=metadata.get("page", "Unknown")
        
        context_parts.append(
            f"""
            Source: {source}
            Page: {page}
            
            Content:
            {document["text"]}
            """
        )
        
        sources.append({
            "source": source,
            "page": page,
            "distance": document["distance"]
        })
    context = "\n\n".join(context_parts)
    
    # Step3: Invoke RAG chain
    answer = rag_chain.invoke({
        "context": context,
        "question": question
    })
    
    return {
        "answer": answer,
        "sources": sources
    }