
from langchain_core.messages import HumanMessage

from app.agent.graph import graph


# Use one thread ID for this conversation
thread_id = "conversation_001"

config = {
    "configurable": {
        "thread_id": thread_id
    }
}


print("\n===== LANGGRAPH AI ASSISTANT =====")

print("Type 'exit' to quit.")

while True:

    question = input("\nYou: ").strip()

    if question.lower() == "exit":
        break

    if not question:
        continue

    try:

        response = graph.invoke(

            {
                "messages": [
                    HumanMessage(content=question)
                ]
            },

            config=config

        )

        final_message = response["messages"][-1]

        print("\nAI:", final_message.content)

    except Exception as error:

        print("\nError:", error)
