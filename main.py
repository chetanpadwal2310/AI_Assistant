
import streamlit as st
import uuid

from pathlib import Path
from langchain_core.messages import HumanMessage

from ingest_pdf import ingest_pdf
from app.agent.graph import graph


# ----------------------------------
# 1. Configure Streamlit
# ----------------------------------

st.set_page_config(
    page_title="AI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Assistant")



# ----------------------------------
# 2. Initialize Session State
# ----------------------------------

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "conversations" not in st.session_state:
    st.session_state.conversations = {
        st.session_state.thread_id: {
            "title": "New Chat",
            "messages": []
        }
    }

if st.session_state.thread_id not in st.session_state.conversations:
    st.session_state.conversations[st.session_state.thread_id] = {
        "title": "New Chat",
        "messages": st.session_state.chat_history.copy()
    }

if "config" not in st.session_state:
    st.session_state.config = {
        "configurable": {
            "thread_id": st.session_state.thread_id
        }
    }





# ----------------------------------
# 3. New Chat and Conversation History
# ----------------------------------

# New Chat button
if st.sidebar.button("➕ New Chat", use_container_width=True):

    new_thread_id = str(uuid.uuid4())

    st.session_state.thread_id = new_thread_id
    st.session_state.chat_history = []

    st.session_state.conversations[new_thread_id] = {
        "title": "New Chat",
        "messages": []
    }

    st.session_state.config = {
        "configurable": {
            "thread_id": new_thread_id
        }
    }

    st.rerun()


# Previous Conversations
st.sidebar.subheader("Previous Conversations")

for conversation_id, conversation in reversed(
    list(st.session_state.conversations.items())
):

    # Display only conversations containing messages
    if conversation["messages"]:

        col1, col2 = st.sidebar.columns([5, 1])

        # Conversation selection button
        with col1:

            if st.button(
                conversation["title"],
                key=f"chat_{conversation_id}",
                use_container_width=True,
                disabled=(conversation_id == st.session_state.thread_id)
            ):

                # Save current conversation
                st.session_state.conversations[
                    st.session_state.thread_id
                ]["messages"] = st.session_state.chat_history.copy()

                # Switch conversation
                st.session_state.thread_id = conversation_id

                st.session_state.chat_history = (
                    st.session_state.conversations[
                        conversation_id
                    ]["messages"].copy()
                )

                # Update LangGraph configuration
                st.session_state.config = {
                    "configurable": {
                        "thread_id": conversation_id
                    }
                }

                st.rerun()

        # Delete conversation button
        with col2:

            if st.button(
                "🗑️",
                key=f"delete_{conversation_id}",
                help="Delete this conversation"
            ):

                # Remove selected conversation
                del st.session_state.conversations[conversation_id]

                # If the active conversation was deleted
                if conversation_id == st.session_state.thread_id:

                    new_thread_id = str(uuid.uuid4())

                    st.session_state.thread_id = new_thread_id
                    st.session_state.chat_history = []

                    st.session_state.conversations[new_thread_id] = {
                        "title": "New Chat",
                        "messages": []
                    }

                    st.session_state.config = {
                        "configurable": {
                            "thread_id": new_thread_id
                        }
                    }

                st.rerun()

# ----------------------------------
# 4. PDF Upload Section
# ----------------------------------

st.sidebar.header("Upload your PDF")

uploaded_file = st.sidebar.file_uploader(
    "Choose a PDF document",
    type=["pdf"]
)


if uploaded_file is not None:

    st.sidebar.write(
        f"Selected: {uploaded_file.name}"
    )

    if st.sidebar.button("Process PDF"):

        try:

            with st.spinner("Processing PDF..."):

                upload_dir = Path("data/uploads")

                upload_dir.mkdir(
                    parents=True,
                    exist_ok=True
                )

                unique_name = (
                    f"{uuid.uuid4().hex}_"
                    f"{Path(uploaded_file.name).name}"
                )

                file_path = upload_dir / unique_name

                with open(file_path, "wb") as file:
                    file.write(uploaded_file.getvalue())

                ingest_pdf(str(file_path))
                
                

            st.sidebar.success(
                "PDF successfully indexed!"
            )
            
            st.session_state.uploaded_pdf = uploaded_file.name

        except Exception as error:

            st.sidebar.error(
                f"PDF processing failed: {error}"
            )


# ----------------------------------
# 5. Display Previous Chat Messages
# ----------------------------------

st.subheader("Chat with your AI Assistant")

for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ----------------------------------
# 6. Chat Input
# ----------------------------------

user_question = st.chat_input(
    "Ask something about your PDF or anything else..."
)


# ----------------------------------
# 7. Invoke LangGraph Agent
# ----------------------------------

if user_question:

    # Display user message
    st.session_state.chat_history.append(
        {
            "role": "user",
            "content": user_question
        }
    )
    
    
    # Update conversation title
    current_conversation = st.session_state.conversations[
        st.session_state.thread_id
    ]

    if current_conversation["title"] == "New Chat":
        current_conversation["title"] = user_question[:30]

    # Save messages
    current_conversation["messages"] = (
        st.session_state.chat_history.copy()
    )


    with st.chat_message("user"):
        st.markdown(user_question)

    try:

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):
                

                
                

                response = graph.invoke(

                    {
                        "messages": [
                            HumanMessage(
                                content=user_question
                            )
                        ]
                    },

                    config=st.session_state.config

                )

                final_message = response["messages"][-1]

                answer = final_message.content

                st.markdown(answer)

        # Save assistant response for Streamlit display
        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "content": answer
            }
        )
        
        # Save updated conversation
        st.session_state.conversations[
            st.session_state.thread_id
        ]["messages"] = st.session_state.chat_history.copy()

    except Exception as error:

        st.error(
            f"An error occurred: {error}"
        )
