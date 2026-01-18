"""
Agent state definition for LangGraph
"""

from langgraph.graph import MessagesState


class AgentState(MessagesState):
    """
    Minimal state for ReAct agent with messages channel
    
    The MessagesState provides:
    - messages: List of messages with automatic append reducer
    """
    pass
