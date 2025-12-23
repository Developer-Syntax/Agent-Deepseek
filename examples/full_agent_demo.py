#!/usr/bin/env python3
"""
Complete Demo: DeepSeek Agent with Emulated Tool Calling

This demonstrates the full architecture for tool calling with DeepSeek Web API,
which doesn't have native tool support.

Architecture:
User → Orchestrator → DeepSeek (text) → Parser → Tool Executor → Loop → Final Answer
"""

import sys
import json
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from syntax.ai.deepseek import Deepseek
from syntax.tools.agent import AgentWithTools, AgentConfig, create_agent
from syntax.tools.executor import ToolExecutor


def demo_basic_agent():
    """Demo 1: Basic agent with file operations"""
    
    print("\n" + "="*80)
    print("DEMO 1: BASIC AGENT - FILE OPERATIONS")
    print("="*80)
    
    # Get bearer token (replace with actual token)
    bearer_token = input("\nEnter your DeepSeek bearer token: ").strip()
    
    if not bearer_token or bearer_token == "YOUR_TOKEN_HERE":
        print("⚠️  Please provide a valid bearer token")
        return
    
    # Create agent
    config = AgentConfig(
        max_iterations=5,
        verbose=True
    )
    
    agent = create_agent(bearer_token, config)
    
    # Task: Read a file and analyze it
    task = """Please read the file 'syntax/tools/definitions.py' and tell me:
1. How many tools are defined?
2. What are the names of the first 3 tools?"""
    
    print(f"\n📝 Task: {task}")
    print("\n🚀 Starting agent loop...\n")
    
    # Run agent
    result = agent.run_agentic_loop(task)
    
    # Display result
    print("\n" + "="*80)
    print("RESULT")
    print("="*80)
    
    if result["success"]:
        print(f"\n✅ Success!")
        print(f"\nFinal Answer:\n{result['final_output']}")
        print(f"\nTotal iterations: {len(result['iterations'])}")
    else:
        print(f"\n❌ Failed: {result['error']}")
    
    # Show iteration details
    print("\n" + "="*80)
    print("ITERATION DETAILS")
    print("="*80)
    
    for iteration in result["iterations"]:
        print(f"\nIteration {iteration.iteration}:")
        print(f"  Action: {iteration.action}")
        if iteration.tool_name:
            print(f"  Tool: {iteration.tool_name}")
            print(f"  Input: {json.dumps(iteration.tool_input, indent=4)}")
            print(f"  Result: {json.dumps(iteration.tool_result, indent=4)[:200]}...")


def demo_multi_tool_agent():
    """Demo 2: Agent using multiple tools in sequence"""
    
    print("\n" + "="*80)
    print("DEMO 2: MULTI-TOOL AGENT")
    print("="*80)
    
    bearer_token = input("\nEnter your DeepSeek bearer token: ").strip()
    
    if not bearer_token or bearer_token == "YOUR_TOKEN_HERE":
        print("⚠️  Please provide a valid bearer token")
        return
    
    config = AgentConfig(
        max_iterations=8,
        verbose=True
    )
    
    agent = create_agent(bearer_token, config)
    
    # Complex task requiring multiple tools
    task = """Create a new file called 'test_output.txt' with the following content:
"This is a test file created by DeepSeek agent."

Then read it back and confirm the content was written correctly.
Finally, delete the file to clean up."""
    
    print(f"\n📝 Task: {task}")
    print("\n🚀 Starting agent loop...\n")
    
    result = agent.run_agentic_loop(task)
    
    print("\n" + "="*80)
    print("RESULT")
    print("="*80)
    
    if result["success"]:
        print(f"\n✅ Success!")
        print(f"\nFinal Answer:\n{result['final_output']}")
        print(f"\nTotal iterations: {len(result['iterations'])}")
        
        # Count tools used
        tools_used = [it.tool_name for it in result["iterations"] if it.tool_name]
        print(f"\nTools used: {', '.join(tools_used)}")
    else:
        print(f"\n❌ Failed: {result['error']}")


def demo_http_request_agent():
    """Demo 3: Agent making HTTP requests"""
    
    print("\n" + "="*80)
    print("DEMO 3: HTTP REQUEST AGENT")
    print("="*80)
    
    bearer_token = input("\nEnter your DeepSeek bearer token: ").strip()
    
    if not bearer_token or bearer_token == "YOUR_TOKEN_HERE":
        print("⚠️  Please provide a valid bearer token")
        return
    
    config = AgentConfig(
        max_iterations=5,
        verbose=True
    )
    
    agent = create_agent(bearer_token, config)
    
    task = """Make a GET request to https://api.github.com/repos/python/cpython 
and tell me:
1. The full name of the repository
2. How many stars it has
3. The main programming language"""
    
    print(f"\n📝 Task: {task}")
    print("\n🚀 Starting agent loop...\n")
    
    result = agent.run_agentic_loop(task)
    
    print("\n" + "="*80)
    print("RESULT")
    print("="*80)
    
    if result["success"]:
        print(f"\n✅ Success!")
        print(f"\nFinal Answer:\n{result['final_output']}")
    else:
        print(f"\n❌ Failed: {result['error']}")


def show_one_complete_cycle():
    """Show exactly ONE complete cycle of the agent"""
    
    print("\n" + "="*80)
    print("ONE COMPLETE AGENT CYCLE - STEP BY STEP")
    print("="*80)
    
    print("""
This demonstrates ONE complete cycle of the agent architecture:

┌─────────────────────────────────────────────────────────────────┐
│                        AGENT CYCLE                              │
└─────────────────────────────────────────────────────────────────┘

Step 1: USER PROMPT
  → "List all files in the current directory"

Step 2: ORCHESTRATOR adds SYSTEM PROMPT
  → System: "You are an AI with tools. Output JSON only..."
  → User: "List all files in the current directory"

Step 3: SEND TO DEEPSEEK (text-only API)
  → HTTP POST to chat.deepseek.com

Step 4: DEEPSEEK RESPONSE (text)
  → {
      "action": "call",
      "tool": "list_directory",
      "input": {"directory_path": "."}
    }

Step 5: PARSER extracts JSON
  → Finds JSON in text (handles code blocks, plain text, etc.)
  → Validates required fields: action, tool, input

Step 6: TOOL EXECUTOR runs the tool
  → executor.execute("list_directory", {"directory_path": "."})
  → Returns: {"success": true, "items": [...], "count": 15}

Step 7: ORCHESTRATOR sends result back to DeepSeek
  → "Tool 'list_directory' executed. Result: {...}"
  → "What is your next action?"

Step 8: DEEPSEEK RESPONSE (final)
  → {
      "action": "final",
      "output": "Found 15 items in the directory: ..."
    }

Step 9: ORCHESTRATOR returns final answer
  → User receives: "Found 15 items in the directory: ..."

┌─────────────────────────────────────────────────────────────────┐
│                     CYCLE COMPLETE!                             │
└─────────────────────────────────────────────────────────────────┘

Key Points:
✅ DeepSeek only sees TEXT (no native tool calling)
✅ Tool calling is EMULATED by the orchestrator
✅ JSON is extracted from plain text responses
✅ Loop continues until action="final"
✅ Error handling: retry on JSON errors, tool errors
    """)


def main_menu():
    """Interactive menu"""
    
    while True:
        print("\n" + "╔" + "="*78 + "╗")
        print("║" + "  DEEPSEEK AGENT WITH TOOL CALLING - DEMO".center(78) + "║")
        print("╚" + "="*78 + "╝")
        
        print("""
Choose a demo:

1. Basic Agent - File Operations
2. Multi-Tool Agent - Create, Read, Delete File
3. HTTP Request Agent - Query GitHub API
4. Show One Complete Cycle (Explanation)
5. Exit

Note: You'll need a valid DeepSeek bearer token for demos 1-3.
Get it from: https://chat.deepseek.com (check browser dev tools)
        """)
        
        choice = input("Enter choice (1-5): ").strip()
        
        if choice == "1":
            demo_basic_agent()
        elif choice == "2":
            demo_multi_tool_agent()
        elif choice == "3":
            demo_http_request_agent()
        elif choice == "4":
            show_one_complete_cycle()
        elif choice == "5":
            print("\n👋 Goodbye!")
            break
        else:
            print("\n❌ Invalid choice")


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║        DeepSeek Agent with Emulated Tool Calling                     ║
║                                                                      ║
║  Architecture: Orchestrator → DeepSeek → Parser → Executor → Loop   ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
    """)
    
    main_menu()
