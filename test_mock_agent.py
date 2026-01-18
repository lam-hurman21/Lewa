"""
Mock Agent Test - Test agent logic without API calls
Useful for development and debugging without credentials
"""

import json
from typing import Dict, Any
from langchain_core.tools import tool
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver


# Mock tools that return fake data
@tool
def mock_list_subjects(subject_type: str = None) -> str:
    """List tracked subjects (mock data)"""
    mock_data = {
        "total_count": 12,
        "subjects": [
            {"id": "1", "name": "Elephant Alpha", "subject_type": "wildlife", "status": "active"},
            {"id": "2", "name": "Rhino Beta", "subject_type": "wildlife", "status": "active"},
            {"id": "3", "name": "Patrol Vehicle 1", "subject_type": "vehicle", "status": "active"},
            {"id": "4", "name": "Elephant Delta", "subject_type": "wildlife", "status": "active"},
            {"id": "5", "name": "Lion Pride", "subject_type": "wildlife", "status": "active"},
        ]
    }
    return json.dumps(mock_data, indent=2)


@tool
def mock_list_events(event_type: str = None, limit: int = 10) -> str:
    """List recent events (mock data)"""
    mock_data = {
        "total_returned": 3,
        "events": [
            {
                "id": "evt-001",
                "event_type": "wildlife_sighting_rep",
                "time": "2024-10-14T10:30:00Z",
                "location": {"latitude": -1.0, "longitude": 36.0},
                "state": "active",
                "priority": 100
            },
            {
                "id": "evt-002",
                "event_type": "fence_rep",
                "time": "2024-10-14T11:00:00Z",
                "location": {"latitude": -1.1, "longitude": 36.1},
                "state": "resolved",
                "priority": 200
            },
            {
                "id": "evt-003",
                "event_type": "patrol_rep",
                "time": "2024-10-14T12:00:00Z",
                "location": {"latitude": -1.2, "longitude": 36.2},
                "state": "active",
                "priority": 50
            }
        ]
    }
    return json.dumps(mock_data, indent=2)


@tool
def mock_list_alerts() -> str:
    """List alert rules (mock data)"""
    mock_data = {
        "total_count": 2,
        "alerts": [
            {"id": "alert-1", "name": "Rhino proximity alert", "condition": "distance < 100m", "enabled": True},
            {"id": "alert-2", "name": "Fence breach alert", "condition": "geofence_exit", "enabled": True}
        ]
    }
    return json.dumps(mock_data, indent=2)


@tool
def mock_get_system_version() -> str:
    """Get system version (mock data)"""
    return json.dumps({"version": "2.0", "release": "2024.10.1", "status": "operational"}, indent=2)


MOCK_TOOLS = [
    mock_list_subjects,
    mock_list_events,
    mock_list_alerts,
    mock_get_system_version,
]


def create_mock_agent():
    """
    Create agent with mock LLM and mock tools
    No API keys required - purely for testing agent logic
    """
    # Mock LLM that responds with predefined messages
    mock_responses = [
        "Let me check the subjects...",
        "I found 12 subjects being tracked including elephants, rhinos, and patrol vehicles.",
    ]
    
    mock_llm = FakeListChatModel(responses=mock_responses)
    memory = MemorySaver()
    
    agent = create_react_agent(
        mock_llm,
        tools=MOCK_TOOLS,
        checkpointer=memory
    )
    
    return agent


def test_mock_agent():
    """Test the mock agent"""
    print("=" * 80)
    print("🧪 Testing Mock Agent (No API Keys Required)")
    print("=" * 80)
    
    agent = create_mock_agent()
    config = {"configurable": {"thread_id": "test-123"}}
    
    test_queries = [
        "List all subjects",
        "Show me recent events",
        "What alerts are configured?",
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'─' * 80}")
        print(f"Test {i}: {query}")
        print(f"{'─' * 80}\n")
        
        inputs = {"messages": [{"role": "user", "content": query}]}
        
        try:
            # Stream events
            for event in agent.stream(inputs, config=config, stream_mode="updates"):
                for node_name, node_output in event.items():
                    if node_name == "agent":
                        print(f"🤖 Agent thinking...")
                    elif node_name == "tools":
                        print(f"🔧 Using tools...")
            
            # Get final state
            final_state = agent.get_state(config)
            messages = final_state.values.get("messages", [])
            
            if messages:
                last_msg = messages[-1]
                if hasattr(last_msg, 'content'):
                    print(f"\n✅ Response: {last_msg.content}\n")
        
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
    
    print("\n" + "=" * 80)
    print("✅ Mock agent test complete!")
    print("=" * 80)


if __name__ == "__main__":
    test_mock_agent()
