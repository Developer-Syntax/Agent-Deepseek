#!/usr/bin/env python3

"""
Contoh: Deepseek Agent dengan Tool Calling
Menunjukkan cara mengintegrasikan tools dengan Deepseek AI
"""

from syntax.ai.deepseek import Deepseek
from syntax.tools import get_all_tools, ToolExecutor
from syntax.tools.agent import AgentWithTools
import json


def example_basic_tools():
    """Contoh 1: Menggunakan tools secara langsung"""
    
    print("=" * 70)
    print("EXAMPLE 1: BASIC TOOL USAGE")
    print("=" * 70)
    
    executor = ToolExecutor()
    
    # List current directory
    print("\n📁 Listing current directory...")
    result = executor.execute("list_directory", {"directory_path": "."})
    
    if result["success"]:
        print(f"Found {result['count']} items")
        for item in result["items"][:5]:
            print(f"  - {item['name']} ({item['type']})")
    
    # Search for files
    print("\n🔍 Searching for Python files...")
    result = executor.execute("search_files", {
        "pattern": ".*\\.py$",
        "directory": "."
    })
    
    if result["success"]:
        print(f"Found {result['total_matches']} Python files")
        for match in result["matches"][:3]:
            print(f"  - {match['file']}")
    
    # Execute shell command
    print("\n⚙️  Executing shell command...")
    result = executor.execute("execute_shell", {
        "command": "python3 --version"
    })
    
    if result["success"]:
        print(f"Output: {result['stdout'].strip()}")


def example_tool_definitions():
    """Contoh 2: Mendapatkan tool definitions untuk dikirim ke Deepseek"""
    
    print("\n" + "=" * 70)
    print("EXAMPLE 2: TOOL DEFINITIONS FOR DEEPSEEK API")
    print("=" * 70)
    
    tools = get_all_tools()
    
    print(f"\n✅ Total {len(tools)} tools tersedia")
    print("\nTool names:")
    
    for tool in tools:
        func = tool["function"]
        print(f"  - {func['name']}: {func['description']}")
    
    # Show format for one tool
    print("\n📋 Example tool format (read_file):")
    read_file_tool = tools[0]
    print(json.dumps(read_file_tool, indent=2))


def example_agent_workflow():
    """
    Contoh 3: Agent workflow
    Demonstrasi bagaimana agent bisa menggunakan tools
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 3: AGENT WORKFLOW")
    print("=" * 70)
    
    # Note: Untuk actual agent loop, gunakan token valid
    bearer_token = "YOUR_BEARER_TOKEN_HERE"
    
    print("\n🤖 Initializing agent...")
    chat = Deepseek(bearer_token)
    executor = ToolExecutor()
    agent = AgentWithTools(chat, executor)
    
    print(f"✓ Agent initialized with {len(agent.available_tools)} tools")
    
    print("\nAvailable tools for agent:")
    for tool in agent.available_tools:
        func = tool["function"]
        print(f"  - {func['name']}")
    
    print("\n⚠️  Note: Actual agent loop requires valid Deepseek token")
    print("Example agent prompt:")
    print('  "Baca file src/main.py dan tampilkan isinya"')
    print('  "Cari semua file dengan pattern *.config dan list isinya"')
    print('  "Execute command `npm list` dan tampilkan hasilnya"')


def example_tool_chaining():
    """Contoh 4: Tool chaining - menggunakan hasil dari satu tool untuk tool berikutnya"""
    
    print("\n" + "=" * 70)
    print("EXAMPLE 4: TOOL CHAINING")
    print("=" * 70)
    
    executor = ToolExecutor()
    
    print("\n📝 Step 1: Create a test file")
    result = executor.execute("write_file", {
        "file_path": "temp_test.txt",
        "content": "This is a test file\nLine 2\nLine 3"
    })
    print(f"✓ File created: {result['message']}")
    
    print("\n📖 Step 2: Read the file back")
    result = executor.execute("read_file", {
        "file_path": "temp_test.txt"
    })
    if result["success"]:
        print(f"✓ Content:\n{result['content']}")
    
    print("\n🗑️  Step 3: Delete the file")
    result = executor.execute("delete_file", {
        "file_path": "temp_test.txt"
    })
    print(f"✓ {result['message']}")


def show_integration_guide():
    """Menunjukkan cara mengintegrasikan tools dengan Deepseek"""
    
    print("\n" + "=" * 70)
    print("INTEGRATION GUIDE")
    print("=" * 70)
    
    print("""
    
    Untuk mengintegrasikan tools dengan Deepseek Chat API:
    
    1. Dapatkan semua tools:
       from syntax.tools import get_all_tools
       tools = get_all_tools()
    
    2. Kirim ke Deepseek saat create chat completion:
       # In future: add tools parameter to send_message()
       response = chat.send_message(
           "Task using tools...",
           tools=tools  # Feature dalam pengembangan
       )
    
    3. Parse tool calls dari response:
       # Deepseek akan return tool_calls di response
       if "tool_calls" in response:
           for tool_call in response["tool_calls"]:
               result = executor.execute(
                   tool_call["function"]["name"],
                   tool_call["function"]["arguments"]
               )
               # Send result kembali ke Deepseek
    
    4. Loop hingga agent selesai
       # Agent terus menggunakan tools sampai response final
    
    """)


if __name__ == "__main__":
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + "  DEEPSEEK AGENT WITH TOOLS - EXAMPLES".center(68) + "║")
    print("╚" + "="*68 + "╝\n")
    
    # Run examples
    example_basic_tools()
    example_tool_definitions()
    example_tool_chaining()
    example_agent_workflow()
    show_integration_guide()
    
    print("\n✅ Examples completed!")
