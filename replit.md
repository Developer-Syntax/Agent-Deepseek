# 📋 Project: DeepSeek AI Agent dengan Tool Calling

**Status:** ✅ FULLY WORKING & TESTED  
**Last Updated:** December 23, 2025  
**Language:** Python 3.11+  

---

## 📌 Project Overview

**DeepSeek AI Agent dengan Tool Calling** adalah sistem AI yang dapat:
- 🤖 Memahami instruksi dalam bahasa natural (Bahasa Indonesia/English)
- 🛠️ Menjalankan 11 tools otomatis (file ops, shell, git, HTTP, env)
- 🔄 Maintain multi-turn conversation context
- 🔁 Handle error & retry automatically
- ✨ Parse dan extract structured JSON responses

**Use Cases:**
- Automation scripting
- Code analysis & refactoring
- File management automation
- DevOps tasks
- Interactive coding assistant

---

## 🎯 Features

### Core Features
- ✅ Agentic Loop (multi-iteration AI decision making)
- ✅ Tool Calling (structured JSON-based tool invocation)
- ✅ Message Threading (maintain conversation context)
- ✅ Error Handling & Retry Logic
- ✅ Server-Sent Events Streaming Parser
- ✅ Fragment-based Response Extraction

### Available Tools (11 total)
| Tool | Function | Use Case |
|------|----------|----------|
| read_file | Baca file | Code analysis, config reading |
| write_file | Create/modify | Generate code, logs |
| execute_shell | Shell commands | Build, deploy, scripts |
| list_directory | List files | File discovery |
| search_files | Pattern matching | Code search, debugging |
| copy_file | Duplicate | Backup, organization |
| delete_file | Remove | Cleanup |
| git_status | Check git status | Version control |
| git_commit | Commit changes | Save changes |
| http_request | HTTP calls | API integration |
| get_env | Read env vars | Config, secrets |

---

## 🏗️ Architecture

### Component Breakdown

```
┌─ syntax/
│  ├─ ai/
│  │  ├─ deepseek.py               # API client (925 lines)
│  │  ├─ response_parser.py         # Response extraction (180+ lines)
│  │  ├─ tool_call_parser.py        # JSON validation (188 lines)
│  │  └─ error_handler.py           # Retry logic
│  │
│  └─ tools/
│     ├─ agent.py                  # Main orchestrator (438 lines)
│     ├─ executor.py               # Tool execution
│     ├─ definitions.py            # Tool definitions
│     └─ README.md                 # Tools documentation
│
├─ examples/
│  ├─ agent_with_tools.py          # Tool calling example
│  └─ full_agent_demo.py           # Full demo
│
├─ test.py                         # Main test file
├─ conversation_example.py         # Multi-turn example
├─ README.md                       # Full documentation (Indonesian)
└─ PANDUAN_PEMULA.md              # Beginner guide (Indonesian)
```

### Data Flow

```
User Input (Natural Language)
    ↓
AgentConfig Setup
    ↓
Deepseek.send_message()
    ├─ POW Challenge Solving
    ├─ Server-Sent Events Streaming
    └─ Response Event Parsing
    ↓
ResponseParser.get_text()
    ├─ Fragment Extraction
    ├─ Batch Update Handling
    └─ Text Consolidation
    ↓
ToolCallParser.parse_and_validate()
    ├─ JSON Extraction
    ├─ Structure Validation
    └─ Fallback Strategies
    ↓
Agent Decision Loop
    ├─ Tool Call? → ToolExecutor
    ├─ Final Answer? → Return Result
    └─ Error? → Retry
    ↓
Final Output
```

---

## 🔧 Recent Fixes (December 23, 2025)

### Problem 1: Parameter Name Error
**File:** `syntax/tools/agent.py` (Line 269)
```python
# BEFORE: message=message (wrong parameter name)
# AFTER: prompt=message (correct parameter name)
```
**Impact:** Fixed "unexpected keyword argument" error

### Problem 2: Event Parsing Bug
**File:** `syntax/ai/deepseek.py` (Lines 613-649)
```python
# BEFORE: Multiple data: lines per event → overwrite
# AFTER: Accumulate all data lines → consolidate
current_event['data_list'].append(data_obj)  # Accumulate
```
**Impact:** Fixed JSON parse errors from fragmented responses

### Problem 3: Fragment Extraction
**File:** `syntax/ai/response_parser.py` (Lines 16-69)
```python
# BEFORE: Couldn't extract from BATCH + APPEND operations
# AFTER: Handle nested structures correctly

# Now supports:
- Fragment APPEND: 'p': 'fragments', 'o': 'APPEND'
- Batch updates: 'v': [...], 'o': 'BATCH'
- Path-based updates: 'content' in path, 'o': 'APPEND'
```
**Impact:** Correct JSON extraction from all response types

### Test Results
```
✅ ITERATION 1: Tool calling works
✅ ITERATION 2: Final answer works
✅ SUCCESS: "There are 20 items in current directory..."
```

---

## 🚀 Quick Start

### 1. Setup
```bash
pip install requests wasmtime
```

### 2. Get Token
- Go to https://deepseek.com
- Get Bearer token from API settings
- Save token

### 3. Run
```python
from syntax.tools.agent import create_agent, AgentConfig

config = AgentConfig(verbose=True)
agent = create_agent("YOUR_TOKEN", config)

result = agent.run_agentic_loop("List files in current directory")
print(result['final_output'])
```

### 4. Result
```
✅ Success: The current directory contains 22 items...
```

---

## 📖 Documentation Files

| File | Purpose | Audience |
|------|---------|----------|
| **README.md** | Full documentation with examples | All levels |
| **PANDUAN_PEMULA.md** | Beginner guide in Indonesian | Beginners |
| **conversation_example.py** | Multi-turn conversation demo | Developers |
| **examples/*.py** | Working examples | Developers |
| **replit.md** | Project metadata (this file) | Developers |

---

## ⚙️ Configuration

### AgentConfig Options
```python
AgentConfig(
    verbose=True,                    # Show progress (default: True)
    debug=True,                      # Show full response (default: False)
    max_iterations=10,               # Max loop iterations (default: 10)
    max_retry_on_json_error=3,       # JSON error retries (default: 3)
    max_retry_on_tool_error=2,       # Tool error retries (default: 2)
    system_prompt_override=None      # Custom system prompt
)
```

### DeepSeek Options
```python
chat.send_message(
    prompt="Your question",
    thinking_enabled=False,          # AI thinking
    search_enabled=False,            # Web search
    use_last_message_as_parent=True, # Auto-threading
    ref_file_ids=[]                  # File references
)
```

---

## 🔐 Security Considerations

1. **Token Management**
   - Never commit token to git
   - Use environment variables: `DEEPSEEK_TOKEN=xxx`
   - Rotate tokens regularly

2. **Tool Safety**
   - `delete_file` is destructive - verify before execute
   - `execute_shell` can run arbitrary commands
   - Implement validation in production

3. **Rate Limiting**
   - Set reasonable `max_iterations` (default: 5-10)
   - Implement cooldowns between requests
   - Monitor API usage

---

## 🐛 Troubleshooting

### Issue: "Can't open file"
**Solution:** Verify file path exists and is accessible

### Issue: "Invalid token"
**Solution:** Generate new token from DeepSeek dashboard

### Issue: "JSON parse error"
**Solution:** Enable `debug=True` to see full response

### Issue: "POW solving failed"
**Solution:** Install wasmtime: `pip install wasmtime`

### Issue: Slow responses
**Solution:** Normal for API calls. Check internet connection.

---

## 📊 Project Statistics

- **Total Lines of Code:** ~2000+
- **Number of Tools:** 11
- **Supported Iterations:** Up to 10 (configurable)
- **Python Version:** 3.11+
- **Dependencies:** requests, wasmtime
- **Documentation:** 3 comprehensive guides

---

## 🎯 Usage Examples

### Simple Task
```python
result = agent.run_agentic_loop("List all Python files")
print(result['final_output'])
```

### Complex Task
```python
result = agent.run_agentic_loop(
    "Read all .py files, count total lines, create summary file"
)
```

### Multi-turn Conversation
```python
chat = Deepseek("TOKEN")
chat.create_session()

r1 = chat.send_message("What is Python?")
r2 = chat.send_message("How do I install it?", use_last_message_as_parent=True)
r3 = chat.send_message("Show me example code", use_last_message_as_parent=True)
```

---

## 📝 Coding Standards

- **Style:** PEP 8 compliant
- **Type Hints:** Used throughout
- **Docstrings:** Present for all functions
- **Comments:** Inline for complex logic
- **Error Handling:** Try-catch with fallbacks

---

## 🔄 Development Workflow

1. **Adding New Tool**
   - Define in `syntax/tools/definitions.py`
   - Implement in `syntax/tools/executor.py`
   - Test with agent

2. **Modifying Parser**
   - Update `syntax/ai/response_parser.py`
   - Test with various response types
   - Check with debug=True

3. **Custom Prompts**
   - Create custom in `system_prompt_override`
   - Test effectiveness
   - Validate JSON format

---

## 🎓 Learning Path

1. **Beginner:**
   - Read `PANDUAN_PEMULA.md`
   - Run `test.py`
   - Try examples

2. **Intermediate:**
   - Read `conversation_example.py`
   - Modify `AgentConfig`
   - Create custom tasks

3. **Advanced:**
   - Read source code (`syntax/`)
   - Add new tools
   - Custom prompts & retry logic

---

## 🚀 Future Enhancements

- [ ] Async/await support
- [ ] Response caching
- [ ] Custom tool registration
- [ ] Streaming output
- [ ] Rate limiting middleware
- [ ] Persistent conversation storage
- [ ] Multi-agent orchestration

---

## 📞 Support Resources

- Full docs: `README.md`
- Beginner guide: `PANDUAN_PEMULA.md`
- Code examples: `examples/`, `conversation_example.py`
- API docs: DeepSeek official docs

---

## 📄 Files Modified (Latest Session)

1. `syntax/tools/agent.py` - Fixed send_message parameter
2. `syntax/ai/deepseek.py` - Fixed event accumulation
3. `syntax/ai/response_parser.py` - Fixed fragment extraction
4. `README.md` - Created comprehensive documentation
5. `PANDUAN_PEMULA.md` - Created beginner guide

---

**Ready to use! Start with: `python test.py`**
