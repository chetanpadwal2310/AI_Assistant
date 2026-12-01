from app.database.connection import (
    Base,
    engine,
    SessionLocal
)

from app.chatbot.memory import (
    create_user,
    create_conversation,
    get_or_create_user
)

from app.chatbot.chat import chat_with_ai

# Create database tables if they don't exist
Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    print("\n==== AI ASSISTANT ======")

    # Enter an existing user ID or create a new user

    user_id = input(
        "\n Enter existing User ID (blank for new user):"
    ).strip()

    if user_id:
        get_or_create_user(db, user_id)
    else:
        user_id = create_user(db)
    
    print("\n User ID: ",user_id)

    # Resume or create a new conversation

    conversation_id = input(
        "\n Enter existing Conversation ID"
        "(blank for new conversation):"
    ).strip()

    if not conversation_id:
        conversation_id = create_conversation(
            db, user_id
        )

    print("\nConversation ID:", conversation_id)
    print("\nChat started! Type 'exit' to quit")

    while True:

        question = input("\nYou: ")

        if question.lower() == "exit":
            break
        if not question.strip():
            continue
        
        answer = chat_with_ai(
            db=db,
            user_message=question,
            conversation_id=conversation_id,
            user_id=user_id
        )

        print("\nAI:", answer)

finally:
    db.close()