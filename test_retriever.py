from app.rag.retriever import retrieve_documents

question = "Which course I have completed?"

results = retrieve_documents(
    query=question,
    top_k=3
)

print("\n===== RETRIEVED DOCUMENTS =====")

for index, result in enumerate(results, start=1):
    
    print(f"\nDocument {index}")
    
    print("Content:")
    print(result["text"])
    
    print("\nMetadata:")
    print(result["metadata"])
    
    print("\nDistance:")
    print(result["distance"])
    
    print("------------------------------")