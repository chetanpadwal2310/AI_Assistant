import uuid
from datetime import datetime, timezone

from app.database.models import(
    User,
    Conversation,
    Message
)

def create_user(db):
    user_id = str(uuid.uuid4())

    user = User(id=user_id)

    db.add(user)
    db.commit()

    return user_id

def create_conversation(db, user_id):
    conversation_id = str(uuid.uuid4())

    conversation = Conversation(
        id=conversation_id,
        user_id=user_id
    )
    db.add(conversation)
    db.commit()

    return conversation_id

""" 
def get_conversation_history(db, conversation_id):

    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation:
        raise ValueError("Conversation not found")

    history = []

    for message in conversation.messages:

        history.append({
            "role": message.role,
            "content": message.content
        })

    return history
    """

def save_message(db, conversation_id, role, content):
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )

    db.add(message)

    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if conversation:
        conversation.updated_at = datetime.now(timezone.utc)
    
    db.commit()

def get_user_conversations(db, user_id):

    return(
        db.query(Conversation)
        .filter(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )

def get_or_create_user(db, user_id):
    user = db.query(User).filter(
        User.id == user_id
    ).first()
    
    if user is None:
        user = User(id=user_id)
        db.add(user)
        db.commit()

    return user

def get_conversation_history(db, conversation_id, user_id):

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        .first()
    )

    if conversation is None:
        raise ValueError("Conversation not found or access denied")
    
    return [
        {
            "role": message.role,
            "content": message.content
        }
        for message in conversation.messages
    ]






