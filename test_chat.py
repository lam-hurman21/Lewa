"""
Chat Test Environment for EarthRanger Agent
Interactive testing with optional mock mode for development without credentials
"""

import os
import sys
from typing import Optional
from dotenv import load_dotenv
from agent.app import create_earthranger_agent, create_agent_with_memory

# Load environment variables from .env file
load_dotenv()


class ChatTestEnvironment:
    """Interactive chat test environment for the EarthRanger agent"""
    
    def __init__(self, mock_mode: bool = False, thread_id: Optional[str] = None):
        """
        Initialize chat test environment
        
        Args:
            mock_mode: If True, uses mock LLM for testing without API keys
            thread_id: Optional thread ID for conversation persistence
        """
        self.mock_mode = mock_mode
        self.thread_id = thread_id or "test-session"
        self.agent = None
        self.config = {"configurable": {"thread_id": self.thread_id}}
        
        print("=" * 80)
        print("🔷 Agent 51 - Chat Test Environment")
        print("=" * 80)
        
        if mock_mode:
            print("⚠️  MOCK MODE: Using simulated responses (no API calls)")
            self._setup_mock_agent()
        else:
            print("🔴 LIVE MODE: Using real OpenAI and EarthRanger APIs")
            self._setup_live_agent()
        
        print(f"💾 Thread ID: {self.thread_id}")
        print("=" * 80)
    
    def _setup_mock_agent(self):
        """Setup agent with mock LLM for testing"""
        try:
            from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
            from langchain_core.messages import AIMessage, ToolCall
            from agent.tools import EARTHRANGER_TOOLS
            from langgraph.prebuilt import create_react_agent
            from langgraph.checkpoint.memory import MemorySaver
            
            # Create mock responses
            mock_responses = [
                AIMessage(
                    content="",
                    tool_calls=[
                        ToolCall(
                            name="list_subjects",
                            args={},
                            id="call_mock_001"
                        )
                    ]
                ),
                AIMessage(
                    content="I found information about tracked subjects. There are currently 12 subjects being monitored including elephants, rhinos, and patrol vehicles."
                )
            ]
            
            mock_llm = FakeMessagesListChatModel(responses=mock_responses)
            memory = MemorySaver()
            
            self.agent = create_react_agent(
                mock_llm,
                tools=EARTHRANGER_TOOLS,
                checkpointer=memory
            )
            
            print("✅ Mock agent initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to setup mock agent: {e}")
            print("\nTip: Mock mode requires langchain-core. Try live mode instead.")
            sys.exit(1)
    
    def _setup_live_agent(self):
        """Setup agent with real OpenAI LLM"""
        # Check for required environment variables
        if not os.getenv('OPENAI_API_KEY'):
            print("\n❌ Error: OPENAI_API_KEY not set")
            print("Please set it in your .env file or environment")
            print("\nOr run in mock mode: python test_chat.py --mock")
            sys.exit(1)
        
        if not os.getenv('EARTHRANGER_TOKEN'):
            print("\n⚠️  Warning: EARTHRANGER_TOKEN not set")
            print("Agent tools will fail without valid credentials")
            print("\nConsider using mock mode: python test_chat.py --mock")
        
        try:
            self.agent = create_agent_with_memory()
            print("✅ Live agent initialized successfully")
        except Exception as e:
            print(f"❌ Failed to setup live agent: {e}")
            sys.exit(1)
    
    def chat(self, message: str):
        """
        Send a message to the agent and get response
        
        Args:
            message: User message
        
        Returns:
            Agent's response
        """
        print(f"\n{'─' * 80}")
        print(f"👤 You: {message}")
        print(f"{'─' * 80}\n")
        
        inputs = {"messages": [{"role": "user", "content": message}]}
        
        try:
            # Stream agent updates
            for event in self.agent.stream(inputs, config=self.config, stream_mode="updates"):
                for node_name, node_output in event.items():
                    if node_name == "agent":
                        messages = node_output.get("messages", [])
                        for msg in messages:
                            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                                for tool_call in msg.tool_calls:
                                    print(f"🔧 Tool: {tool_call['name']}")
                                    if tool_call.get('args'):
                                        print(f"   Args: {tool_call['args']}")
                    
                    elif node_name == "tools":
                        messages = node_output.get("messages", [])
                        for msg in messages:
                            if hasattr(msg, 'content'):
                                content = str(msg.content)
                                if len(content) > 300:
                                    print(f"📊 Result: {content[:300]}...")
                                else:
                                    print(f"📊 Result: {content}")
            
            # Get final response
            final_state = self.agent.get_state(self.config)
            final_messages = final_state.values.get("messages", [])
            
            if final_messages:
                last_message = final_messages[-1]
                if hasattr(last_message, 'content'):
                    print(f"\n🤖 Agent: {last_message.content}\n")
                    return last_message.content
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted")
            return None
        except Exception as e:
            print(f"\n❌ Error: {e}")
            return None
    
    def run_interactive(self):
        """Run interactive chat loop"""
        print("\n📝 Interactive Mode")
        print("Type your message and press Enter. Type 'exit', 'quit', or 'q' to end.\n")
        
        while True:
            try:
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("\n👋 Goodbye!")
                    break
                
                self.chat(user_input)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except EOFError:
                print("\n\n👋 Goodbye!")
                break


def run_test_scenarios(env: ChatTestEnvironment):
    """Run predefined test scenarios"""
    print("\n🧪 Running Test Scenarios")
    print("=" * 80)
    
    scenarios = [
        "What is the system version?",
        "List all subjects being tracked",
        "Show me recent events",
        "What alert rules are configured?",
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n\n{'#' * 80}")
        print(f"# Test Scenario {i}/{len(scenarios)}")
        print(f"{'#' * 80}")
        
        env.chat(scenario)
        
        if i < len(scenarios):
            input("\nPress Enter to continue to next scenario...")
    
    print("\n\n✅ All test scenarios completed")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Chat Test Environment for EarthRanger Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode with live APIs
  python test_chat.py
  
  # Interactive mode with mock (no API keys needed)
  python test_chat.py --mock
  
  # Run test scenarios
  python test_chat.py --scenarios
  
  # Single query
  python test_chat.py --query "What subjects are tracked?"
  
  # Custom thread ID for conversation persistence
  python test_chat.py --thread-id my-test-session
        """
    )
    
    parser.add_argument(
        '--mock',
        action='store_true',
        help='Use mock mode (no API keys required)'
    )
    
    parser.add_argument(
        '--thread-id',
        type=str,
        help='Thread ID for conversation persistence'
    )
    
    parser.add_argument(
        '--query',
        type=str,
        help='Single query to test'
    )
    
    parser.add_argument(
        '--scenarios',
        action='store_true',
        help='Run predefined test scenarios'
    )
    
    args = parser.parse_args()
    
    # Create test environment
    env = ChatTestEnvironment(
        mock_mode=args.mock,
        thread_id=args.thread_id
    )
    
    # Route to appropriate mode
    if args.scenarios:
        run_test_scenarios(env)
    elif args.query:
        env.chat(args.query)
    else:
        env.run_interactive()


if __name__ == "__main__":
    main()
