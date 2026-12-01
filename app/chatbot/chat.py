from openai import OpenAI

from app.config import OPENAI_API_KEY, LLM_MODEL
from app.chatbot.memory import(
    get_conversation_history,
    save_message
)

client = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url="https://aicredits.in/v1"
)

def chat_with_ai(db, user_message, conversation_id, user_id):

    # Step1: Retrieve previous messages from SQLite
    history = get_conversation_history(
        db,
        conversation_id,
        user_id
    )

    # Step2: Prepare messages for the LLM
    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful AI assistant."
                "Use previous conversation contxt"
                "when answering questions."
            )
        }
    ]

    #Step3: Add recent conversation context
    messages.extend(history[-20:])

    #Step4: Add current user question
    messages.append({
        "role": "user",
        "content": user_message
    })

    #Step5: Send conversation to OpenAI

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=messages
    )

    answer = response.choices[0].message.content

    #Step6: Keep(Persist) messages in SQLite
    
    save_message(
        db, conversation_id, "user", user_message
    )

    save_message(
        db,conversation_id,"assistant", answer
    )
    
    return answer