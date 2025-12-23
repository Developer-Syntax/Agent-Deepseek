# ⚡ Quick Reference - Cheat Sheet

## 🚀 30-Second Setup

```python
from syntax.tools.agent import create_agent, AgentConfig

config = AgentConfig(verbose=True)
agent = create_agent("YOUR_TOKEN", config)

result = agent.run_agentic_loop("Your question here")
print(result['final_output'])
```

---

## 🎯 Common Tasks

### List Files
```python
agent.run_agentic_loop("List all files in current directory")
```

### Read File
```python
agent.run_agentic_loop("Read file test.py and tell me what it does")
```

### Search Files
```python
agent.run_agentic_loop("Search for 'import' in all .py files")
```

### Run Shell Command
```python
agent.run_agentic_loop("Execute: python test.py")
```

### Create File
```python
agent.run_agentic_loop("Create file test.txt with content: Hello World")
```

### Copy File
```python
agent.run_agentic_loop("Copy folder syntax to backup_syntax")
```

### Check Git Status
```python
agent.run_agentic_loop("What files are not committed yet?")
```

### Commit Changes
```python
agent.run_agentic_loop("Commit with message: fix bug in agent")
```

---

## 🔧 Config Options

```python
AgentConfig(
    verbose=True,                    # 📊 Show progress
    debug=True,                      # 🐛 Show full response
    max_iterations=5,                # 🔄 Max iterations
    max_retry_on_json_error=3,       # ↩️ Retry count
    max_retry_on_tool_error=2        # ↩️ Tool retry
)
```

---

## 💬 Multi-Turn Conversation

```python
from syntax.ai.deepseek import Deepseek

chat = Deepseek("TOKEN")
chat.create_session()

# Turn 1
r1 = chat.send_message("Who is the president?")

# Turn 2 - Auto-thread to Turn 1
r2 = chat.send_message(
    "How long is their term?",
    use_last_message_as_parent=True
)

# Turn 3 - Auto-thread to Turn 2
r3 = chat.send_message(
    "What are their achievements?",
    use_last_message_as_parent=True
)
```

---

## 🛠️ All 11 Tools

| Tool | Quick Command |
|------|---------------|
| 📖 read_file | `"Read file config.py"` |
| ✍️ write_file | `"Create file test.txt with 'hello'"` |
| 🖥️ execute_shell | `"Execute: ls -la"` |
| 📁 list_directory | `"List files in current folder"` |
| 🔍 search_files | `"Find 'import' in .py files"` |
| 📋 copy_file | `"Copy file.txt to backup.txt"` |
| 🗑️ delete_file | `"Delete file test.txt"` |
| 🌳 git_status | `"Show git status"` |
| 💾 git_commit | `"Commit message: 'first commit'"` |
| 🌐 http_request | `"GET https://api.example.com"` |
| 🔑 get_env | `"Get API_KEY environment variable"` |

---

## ⚠️ Error Handling

```python
result = agent.run_agentic_loop("Your task")

if result["success"]:
    print("✅", result['final_output'])
else:
    print("❌ Error:", result['error'])
    
    # Debug info
    for it in result['iterations']:
        print(f"  {it.iteration}: {it.action}")
```

---

## 🐛 Debugging

### Enable Debug Mode
```python
config = AgentConfig(debug=True, verbose=True)
```

### Check Iterations
```python
for iteration in result['iterations']:
    print(f"{iteration.iteration}: {iteration.action}")
    if iteration.error:
        print(f"  Error: {iteration.error}")
```

### Full Response
```python
print(iteration.response_text[:1000])  # First 1000 chars
```

---

## 📝 Response Parser

```python
from syntax.ai.response_parser import ResponseParser

parser = ResponseParser(response['data'])
text = parser.get_text()           # Extract text
summary = parser.get_summary()     # Get stats
```

---

## 🔗 API Integration

```python
from syntax.ai.deepseek import Deepseek

chat = Deepseek("TOKEN")
session = chat.create_session()

response = chat.send_message(
    "Your message",
    thinking_enabled=True,         # Enable thinking
    search_enabled=False,          # Enable web search
    ref_file_ids=[]                # Add file references
)

if response['success']:
    print(response['message_id'])
    print(response['data'])
```

---

## 🎯 Best Practices

✅ **DO:**
- Be specific in questions
- Break down complex tasks
- Check result['success'] before using output
- Use debug=True when troubleshooting
- Monitor API usage

❌ **DON'T:**
- Share token publicly
- Use infinite loops with max_iterations
- Run dangerous commands without review
- Ignore error messages
- Commit token to git

---

## 🔐 Security Checklist

- [ ] Token in environment variable (not hardcoded)
- [ ] `.gitignore` includes token file
- [ ] Reviewed dangerous tool usage
- [ ] Set reasonable max_iterations
- [ ] API rate limiting configured
- [ ] Audit logging enabled

---

## 📚 Documentation Map

| File | Use For |
|------|---------|
| **README.md** | Full documentation & examples |
| **PANDUAN_PEMULA.md** | Learning from scratch |
| **QUICK_REFERENCE.md** | Quick lookups (this file) |
| **conversation_example.py** | Multi-turn examples |
| **examples/** | Working code examples |
| **replit.md** | Project metadata |

---

## 🚀 Getting Started

```bash
# 1. Install dependencies
pip install requests wasmtime

# 2. Get token from https://deepseek.com

# 3. Run test
python test.py

# 4. See output
# ✅ Success: The current directory contains...
```

---

## 🎓 Learning Path

1. **5 min:** Read this file
2. **15 min:** Read PANDUAN_PEMULA.md
3. **10 min:** Run test.py
4. **20 min:** Try examples/
5. **30+ min:** Read README.md for deep dive

---

## 💡 Pro Tips

1. **Combine tasks:** "Read file.txt, count lines, and create summary"
2. **Use debug mode:** Set `debug=True` to see AI thinking
3. **Save results:** `with open('result.txt', 'w') as f: f.write(output)`
4. **Batch operations:** One agent call per logical task
5. **Error recovery:** Catch errors and retry with clearer instructions

---

**Last Updated:** December 23, 2025  
**Status:** ✅ Working & Tested  
**Version:** 1.0  

---

Need help? Check README.md or PANDUAN_PEMULA.md!
