from langchain_openai import ChatOpenAI

from langchain_core.messages import SystemMessage

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.prebuilt import (
    ToolNode,
    tools_condition
)


from app.config import (
    OPENAI_API_KEY,
    LLM_MODEL
)


from app.agent.state import AgentState
from app.agent.tools import tools

#1. Initialize LLM
 
llm = ChatOpenAI(
    model=LLM_MODEL,
    api_key=OPENAI_API_KEY,
    temperature=0,
    base_url="https://api.aicredits.in/v1"
)

#2. Bind tools to the LLM

llm_with_tools = llm.bind_tools(tools)

#3. Define the agent node

def call_agent(state: AgentState):
    
    system_prompt = SystemMessage(
        content="""
        You are a helpful general-purpose AI assistant.
        
        You have access to the following tools:
        
        1. calculator:
        Use for mathematical calculations.
        
        2. search_knowledge_base:
        Use for questions about uploaded PDF documents.
        
        CRITICAL RULES:
        - Whenever the user has uploaded a document or asks any question that could relate to a document, PDF, file, notes, or specific topic in their knowledge base, you MUST call `search_knowledge_base` FIRST before answering.
        - Do NOT answer from your own general knowledge if an uploaded document is active unless `search_knowledge_base` returns no relevant information.
        - Use `calculator` for math calculations.
        - Never fabricate tool outputs.
        """
    )
    
    response = llm_with_tools.invoke(
        [system_prompt] + state["messages"]
    )
    
    return {
        "messages": [response]
    }
    
#4. Create the tool execution node
tool_node = ToolNode(
    tools,
    handle_tool_errors=True
)

#5. Build the graph

builder = StateGraph(AgentState)

builder.add_node(
    "agent",
    call_agent
)

builder.add_node(
    "tools",
    tool_node
)

#6. Define graph connections

builder.add_edge(
    START,
    "agent"
)

# Conditional routing:
# If LLM requests a tool -> tools
# Otherwise -> END

builder.add_conditional_edges(
    "agent",
    tools_condition,
    {
        "tools": "tools",
        END: END
    }
)

# After tool execution, return to agent

builder.add_edge(
    "tools",
    "agent"
)

#7. Compile graph with checkpointing

import os
import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver


# Create database directory if it doesn't exist
os.makedirs("database", exist_ok=True)


# Connect to SQLite database
connection = sqlite3.connect(
    "database/langgraph_checkpoints.sqlite",
    check_same_thread=False
)


# Create SQLite checkpointer
checkpointer = SqliteSaver(connection)

# Initialize checkpoint tables
checkpointer.setup()


# Compile graph with persistent checkpointing
graph = builder.compile(
    checkpointer=checkpointer
)