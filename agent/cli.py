"""
CLI runner for EarthRanger LangGraph agent
"""

import sys
import argparse
from typing import Optional
from agent.app import create_earthranger_agent, create_agent_with_memory


def run_agent(
    prompt: str,
    thread_id: Optional[str] = None,
    model: str = "gpt-4o-mini",
    stream: bool = True
):
    """
    Run the EarthRanger agent with a prompt
    
    Args:
        prompt: User's query or instruction
        thread_id: Optional thread ID for conversation persistence
        model: OpenAI model name
        stream: Whether to stream responses
    """
    print("="*80)
    print("🔷 Agent 51 - EarthRanger Conservation Intelligence")
    print("="*80)
    print(f"\n📝 Query: {prompt}\n")
    
    # Create agent with or without memory
    if thread_id:
        print(f"💾 Using thread: {thread_id}\n")
        agent = create_agent_with_memory(model_name=model)
        config = {"configurable": {"thread_id": thread_id}}
    else:
        agent = create_earthranger_agent(model_name=model)
        config = {}
    
    # Prepare input
    inputs = {"messages": [{"role": "user", "content": prompt}]}
    
    try:
        if stream:
            # Stream agent updates
            print("🤖 Processing...\n")
            
            for event in agent.stream(inputs, config=config, stream_mode="updates"):
                for node_name, node_output in event.items():
                    if node_name == "agent":
                        # Agent reasoning/response
                        messages = node_output.get("messages", [])
                        for msg in messages:
                            if hasattr(msg, 'content') and msg.content:
                                print(f"💭 Agent: {msg.content[:200]}...")
                            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                                for tool_call in msg.tool_calls:
                                    print(f"\n🔧 Calling tool: {tool_call['name']}")
                                    if tool_call.get('args'):
                                        print(f"   Args: {tool_call['args']}")
                    
                    elif node_name == "tools":
                        # Tool results
                        messages = node_output.get("messages", [])
                        for msg in messages:
                            if hasattr(msg, 'content'):
                                # Truncate long tool responses
                                content = str(msg.content)
                                if len(content) > 300:
                                    content = content[:300] + "..."
                                print(f"📊 Tool result: {content}\n")
            
            # Get final response
            print("\n" + "="*80)
            print("✅ Final Response:")
            print("="*80)
            
            final_state = agent.get_state(config)
            final_messages = final_state.values.get("messages", [])
            if final_messages:
                last_message = final_messages[-1]
                if hasattr(last_message, 'content'):
                    print(f"\n{last_message.content}\n")
        
        else:
            # Non-streaming mode
            result = agent.invoke(inputs, config=config)
            messages = result.get("messages", [])
            
            if messages:
                last_message = messages[-1]
                print("\n✅ Response:")
                print("="*80)
                print(f"\n{last_message.content}\n")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(0)
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)
    
    print("="*80)


def interactive_mode(model: str = "gpt-4o-mini"):
    """
    Interactive CLI mode with conversation persistence
    """
    print("="*80)
    print("🔷 Agent 51 - Interactive Mode")
    print("="*80)
    print("Elite conservation intelligence at your service.")
    print("Type your queries below. Type 'exit' or 'quit' to end.\n")
    
    # Generate a thread ID for this session
    import uuid
    thread_id = f"cli-session-{uuid.uuid4().hex[:8]}"
    print(f"💾 Session ID: {thread_id}\n")
    
    agent = create_agent_with_memory(model_name=model)
    config = {"configurable": {"thread_id": thread_id}}
    
    while True:
        try:
            prompt = input("You: ").strip()
            
            if not prompt:
                continue
            
            if prompt.lower() in ['exit', 'quit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            print()
            
            # Run agent
            inputs = {"messages": [{"role": "user", "content": prompt}]}
            
            for event in agent.stream(inputs, config=config, stream_mode="updates"):
                for node_name, node_output in event.items():
                    if node_name == "agent":
                        messages = node_output.get("messages", [])
                        for msg in messages:
                            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                                for tool_call in msg.tool_calls:
                                    print(f"🔧 Using tool: {tool_call['name']}")
                    
                    elif node_name == "tools":
                        messages = node_output.get("messages", [])
                        for msg in messages:
                            if hasattr(msg, 'content'):
                                content = str(msg.content)
                                if len(content) > 200:
                                    content = content[:200] + "..."
                                print(f"📊 {content}")
            
            # Get final response
            final_state = agent.get_state(config)
            final_messages = final_state.values.get("messages", [])
            if final_messages:
                last_message = final_messages[-1]
                if hasattr(last_message, 'content'):
                    print(f"\nAgent: {last_message.content}\n")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        
        except Exception as e:
            print(f"\n❌ Error: {str(e)}\n")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Agent 51 - EarthRanger Conservation Intelligence CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single query
  python -m agent.cli "What subjects are being tracked?"
  
  # With conversation persistence
  python -m agent.cli --thread-id my-session "Show me recent events"
  
  # Interactive mode
  python -m agent.cli --interactive
  
  # Use different model
  python -m agent.cli --model gpt-4o "Analyze alert patterns"
        """
    )
    
    parser.add_argument(
        'prompt',
        nargs='?',
        help='Query or instruction for the agent'
    )
    
    parser.add_argument(
        '-i', '--interactive',
        action='store_true',
        help='Start interactive mode'
    )
    
    parser.add_argument(
        '-t', '--thread-id',
        type=str,
        help='Thread ID for conversation persistence'
    )
    
    parser.add_argument(
        '-m', '--model',
        type=str,
        default='o3-mini',
        help='OpenAI model to use (default: o3-mini)'
    )
    
    parser.add_argument(
        '--no-stream',
        action='store_true',
        help='Disable streaming output'
    )
    
    args = parser.parse_args()
    
    # Check for required environment variables
    import os
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ Error: OPENAI_API_KEY not set in environment")
        print("\nPlease set your OpenAI API key:")
        print("  export OPENAI_API_KEY=your-key-here")
        sys.exit(1)
    
    if not os.getenv('EARTHRANGER_TOKEN'):
        print("❌ Error: EARTHRANGER_TOKEN not set in environment")
        print("\nPlease configure your .env file with EarthRanger credentials")
        sys.exit(1)
    
    # Route to appropriate mode
    if args.interactive:
        interactive_mode(model=args.model)
    elif args.prompt:
        run_agent(
            prompt=args.prompt,
            thread_id=args.thread_id,
            model=args.model,
            stream=not args.no_stream
        )
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
