
from app.rag.qa import answer_with_rag


print("\n===== LANGCHAIN RAG CHATBOT =====")

while True:

    question = input("\nYou: ").strip()

    if question.lower() == "exit":
        break

    if not question:
        continue

    result = answer_with_rag(question)

    print("\nAI:", result["answer"])

    print("\n===== SOURCES =====")

    for source in result["sources"]:

        print(
            f"File: {source['source']}"
        )

        print(
            f"Page: {source['page']}"
        )

        print(
            f"Distance: {source['distance']:.4f}"
        )
