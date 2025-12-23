# Tools Module untuk Deepseek Agent

Modul ini menyediakan tool calling capabilities untuk mengintegrasikan Deepseek AI dengan sistem external.

## Struktur

- `definitions.py` - Tool definitions dalam format Deepseek-compatible
- `executor.py` - Tool execution engine
- `agent.py` - Agent dengan tool calling support

## Tools Tersedia

- **File Operations**: read_file, write_file, copy_file, delete_file
- **Directory**: list_directory, search_files
- **Shell**: execute_shell
- **Git**: git_status, git_commit
- **HTTP**: http_request
- **Environment**: get_env

## Penggunaan

### 1. Mendapatkan Tool Definitions

```python
from syntax.tools import get_all_tools

tools = get_all_tools()
# Gunakan ini saat mengirim request ke Deepseek API
```

### 2. Menggunakan Tool Executor

```python
from syntax.tools import ToolExecutor

executor = ToolExecutor()

# Execute tool
result = executor.execute("read_file", {
    "file_path": "example.py",
    "max_lines": 10
})

print(result)  # {"success": True, "content": "...", "lines_read": 10}
```

### 3. Menggunakan Agent

```python
from syntax.ai.deepseek import Deepseek
from syntax.tools import ToolExecutor
from syntax.tools.agent import AgentWithTools

# Initialize
chat = Deepseek(bearer_token)
executor = ToolExecutor()
agent = AgentWithTools(chat, executor)

# Run agent loop
result = agent.run_agentic_loop(
    user_prompt="Baca file config.py dan tambahkan logging",
    max_iterations=5
)
```

## Format Tool dalam Deepseek API

Tools harus dikirim dalam format ini ke Deepseek:

```json
{
  "type": "function",
  "function": {
    "name": "tool_name",
    "description": "Tool description",
    "parameters": {
      "type": "object",
      "properties": {
        "param1": {"type": "string", "description": "..."}
      },
      "required": ["param1"]
    }
  }
}
```

## Integrasi dengan Deepseek Chat

Untuk menggunakan tools dalam chat:

```python
from syntax.ai.deepseek import Deepseek
from syntax.tools import get_all_tools

chat = Deepseek(bearer_token)
chat.create_session()

tools = get_all_tools()

# Dalam future release, tools akan diintegrasikan ke send_message()
response = chat.send_message(
    "Buat file baru dengan konten ...",
    # tools=tools  # Feature coming soon
)
```
