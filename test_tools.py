"""
Tool Testing Script
Test individual EarthRanger tools without running the full agent
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()


def test_tool_imports():
    """Test that all tools can be imported"""
    print("=" * 80)
    print("🔧 Testing Tool Imports")
    print("=" * 80)
    
    try:
        from agent.tools import (
            get_system_version,
            get_current_user,
            list_subjects,
            list_event_types,
            list_events,
            list_alerts,
            list_subject_sources,
            list_observations,
            EARTHRANGER_TOOLS
        )
        
        print(f"\n✅ Successfully imported {len(EARTHRANGER_TOOLS)} tools:")
        for tool in EARTHRANGER_TOOLS:
            print(f"   - {tool.name}: {tool.description[:60]}...")
        
        return EARTHRANGER_TOOLS
    
    except Exception as e:
        print(f"\n❌ Failed to import tools: {e}")
        sys.exit(1)


def test_tool_execution(tools):
    """Test executing tools with real API calls"""
    print("\n" + "=" * 80)
    print("🚀 Testing Tool Execution (Live API Calls)")
    print("=" * 80)
    
    if not os.getenv('EARTHRANGER_TOKEN'):
        print("\n⚠️  EARTHRANGER_TOKEN not set. Skipping live tests.")
        print("Set your token in .env to test with real API")
        return
    
    # Test safe read-only tools
    test_cases = [
        ("get_system_version", {}),
        ("get_current_user", {}),
        ("list_subjects", {"subject_type": None}),
        ("list_event_types", {}),
        ("list_events", {"limit": 5}),
        ("list_alerts", {}),
    ]
    
    for tool_name, args in test_cases:
        print(f"\n{'─' * 80}")
        print(f"🔧 Testing: {tool_name}")
        print(f"   Args: {args}")
        print(f"{'─' * 80}\n")
        
        # Find the tool
        tool = next((t for t in tools if t.name == tool_name), None)
        
        if not tool:
            print(f"❌ Tool '{tool_name}' not found")
            continue
        
        try:
            # Invoke the tool
            result = tool.invoke(args)
            
            # Display result (truncated)
            if len(str(result)) > 500:
                print(f"✅ Result: {str(result)[:500]}...\n")
            else:
                print(f"✅ Result: {result}\n")
        
        except Exception as e:
            print(f"❌ Error: {e}\n")


def test_tool_schemas():
    """Test tool schemas and metadata"""
    print("\n" + "=" * 80)
    print("📋 Tool Schemas and Metadata")
    print("=" * 80)
    
    from agent.tools import EARTHRANGER_TOOLS
    
    for tool in EARTHRANGER_TOOLS:
        print(f"\n{'─' * 80}")
        print(f"Tool: {tool.name}")
        print(f"{'─' * 80}")
        print(f"Description: {tool.description}")
        
        if hasattr(tool, 'args_schema') and tool.args_schema:
            print(f"\nInput Schema:")
            schema = tool.args_schema.schema()
            
            if 'properties' in schema:
                for prop_name, prop_info in schema['properties'].items():
                    prop_type = prop_info.get('type', 'unknown')
                    prop_desc = prop_info.get('description', 'No description')
                    required = prop_name in schema.get('required', [])
                    req_marker = " (required)" if required else " (optional)"
                    print(f"  - {prop_name}: {prop_type}{req_marker}")
                    print(f"    {prop_desc}")


def main():
    """Main test runner"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Test EarthRanger tools",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test tool imports only
  python test_tools.py --imports-only
  
  # Test with live API calls (requires credentials)
  python test_tools.py --live
  
  # Show tool schemas
  python test_tools.py --schemas
  
  # Run all tests
  python test_tools.py --all
        """
    )
    
    parser.add_argument(
        '--imports-only',
        action='store_true',
        help='Only test tool imports'
    )
    
    parser.add_argument(
        '--live',
        action='store_true',
        help='Test with live API calls (requires credentials)'
    )
    
    parser.add_argument(
        '--schemas',
        action='store_true',
        help='Display tool schemas'
    )
    
    parser.add_argument(
        '--all',
        action='store_true',
        help='Run all tests'
    )
    
    args = parser.parse_args()
    
    # Default to imports only if no args specified
    if not any([args.imports_only, args.live, args.schemas, args.all]):
        args.imports_only = True
    
    # Test imports
    if args.imports_only or args.all:
        tools = test_tool_imports()
    else:
        from agent.tools import EARTHRANGER_TOOLS
        tools = EARTHRANGER_TOOLS
    
    # Test schemas
    if args.schemas or args.all:
        test_tool_schemas()
    
    # Test live execution
    if args.live or args.all:
        test_tool_execution(tools)
    
    print("\n" + "=" * 80)
    print("✅ Tool testing complete!")
    print("=" * 80)


if __name__ == "__main__":
    main()
