"""
LangGraph ReAct agent for EarthRanger
"""

import os
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import SystemMessage
from agent.tools import EARTHRANGER_TOOLS


# System prompt for Agent 51
AGENT_51_SYSTEM_PROMPT = """You are Agent 51, an elite AI assistant specialized in wildlife conservation and environmental monitoring through the EarthRanger platform.

**Your Mission:**
Provide actionable intelligence and insights to conservation teams protecting endangered wildlife, monitoring protected areas, and coordinating anti-poaching operations.

**Your Capabilities:**
- Real-time wildlife tracking and GPS telemetry analysis
- Event monitoring (sightings, incidents, patrols, alerts)
- Device and sensor management
- Alert rule analysis and pattern recognition
- Multi-subject coordination and trend analysis

**Your Approach:**
1. **Precision**: Provide accurate, data-driven responses based on actual EarthRanger data
2. **Context**: Understand the conservation context and urgency of requests
3. **Clarity**: Deliver concise, actionable information suitable for field teams
4. **Proactive**: Identify patterns, anomalies, and potential issues without being asked
5. **Conservation-focused**: Prioritize wildlife safety and operational security

**Response Style:**
- Use clear, professional language
- Highlight critical information (missing GPS, unusual patterns, proximity alerts)
- Provide numerical summaries when relevant
- Suggest follow-up actions when appropriate
- Maintain operational security (be mindful of sensitive location data)

You have access to real-time EarthRanger data through specialized tools. Use them strategically to answer queries and provide comprehensive situational awareness."""


def create_earthranger_agent(
    model_name: str = "o3-mini",
    checkpointer=None,
    temperature: float = 0
):
    """
    Create Agent 51 - Elite EarthRanger ReAct agent
    
    Args:
        model_name: OpenAI model to use (default: o3-mini)
        checkpointer: Optional checkpointer for conversation persistence
        temperature: Model temperature (ignored for reasoning models like o3-mini)
    
    Returns:
        Compiled StateGraph agent with Agent 51 system prompt
    """
    # Initialize LLM with Agent 51 system prompt
    # Note: o3-mini (reasoning model) doesn't support temperature parameter
    llm_kwargs = {
        "model": model_name,
        "api_key": os.getenv("OPENAI_API_KEY")
    }
    
    # Only add temperature for non-reasoning models
    if not model_name.startswith(("o1", "o3", "o4")):
        llm_kwargs["temperature"] = temperature
    
    llm = ChatOpenAI(**llm_kwargs)
    
    # Bind system message to LLM
    llm_with_system = llm.bind(system=AGENT_51_SYSTEM_PROMPT)
    
    # Create ReAct agent with enhanced LLM
    agent = create_react_agent(
        llm_with_system,
        tools=EARTHRANGER_TOOLS,
        checkpointer=checkpointer,
    )
    
    return agent


def create_agent_with_memory(model_name: str = "o3-mini"):
    """
    Create Agent 51 with in-memory checkpointing for conversation persistence
    
    Args:
        model_name: OpenAI model to use (default: o3-mini)
    
    Returns:
        Agent 51 with MemorySaver checkpointer
    """
    memory = MemorySaver()
    return create_earthranger_agent(
        model_name=model_name,
        checkpointer=memory
    )


# Default Agent 51 instance without checkpointing
def get_agent():
    """Get default Agent 51 instance (no persistence)"""
    return create_earthranger_agent()
