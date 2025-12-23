# 🤖 DeepSeek AI Agent dengan Tool Calling

> Sebuah sistem AI cerdas yang bisa menjalankan perintah di komputer Anda secara otomatis!

## 📌 Ringkasan Singkat

Ini adalah program Python yang menghubungkan **AI DeepSeek** dengan **peralatan (tools)** di komputer Anda. AI ini bisa mengerti perintah Anda dalam bahasa manusia, kemudian secara otomatis menjalankan tugas yang diperlukan seperti membaca file, membuat file, menjalankan perintah shell, dan banyak lagi.

**Contoh penggunaan:**
- Anda: "List semua file di folder current"
- AI: 🤖 Secara otomatis list folder, parse hasilnya, dan kasih jawaban
- Anda: "Baca file config.py dan hitung jumlah barisnya"
- AI: 🤖 Baca file, hitung, kasih jawaban

---

## 🎯 Apa yang Bisa Dilakukan?

### 🛠️ Tools yang Tersedia

Sistem ini punya **11 alat** yang bisa dijalankan AI:

| Tool | Fungsi | Contoh Penggunaan |
|------|--------|------------------|
| 📖 **read_file** | Baca isi file | Membaca konfigurasi, kode, dokumen |
| ✍️ **write_file** | Buat atau ubah file | Membuat file baru, menulis log |
| 🖥️ **execute_shell** | Jalankan perintah terminal | `ls`, `mkdir`, `python script.py` |
| 📁 **list_directory** | Lihat daftar folder/file | Explore struktur folder |
| 🔍 **search_files** | Cari pola dalam file | Cari kata kunci di code |
| 📋 **copy_file** | Copy file atau folder | Backup file, duplikasi |
| 🗑️ **delete_file** | Hapus file atau folder | Clean up, remove |
| 🌳 **git_status** | Cek status git repo | Lihat perubahan yang belum di-commit |
| 💾 **git_commit** | Commit ke git | Simpan perubahan di version control |
| 🌐 **http_request** | Buat request HTTP | GET/POST ke API |
| 🔑 **get_env** | Baca environment variable | Ambil API key, password |

---

## 🚀 Cara Mulai (Untuk Pemula)

### 1️⃣ Siapkan Environment

Pastikan Python 3.11+ sudah terinstall:
```bash
python3 --version
```

### 2️⃣ Install Dependencies

```bash
pip install requests wasmtime
```

Atau gunakan `uv`:
```bash
uv pip install
```

### 3️⃣ Dapatkan API Token DeepSeek

1. Buka https://deepseek.com
2. Login atau buat akun
3. Buka pengaturan, dapatkan "Bearer Token"
4. Simpan token di tempat aman

### 4️⃣ Jalankan Program

Edit file `test.py` dan ganti token:

```python
# Dari yang ini:
agent = create_agent("YOUR_TOKEN_HERE", config)

# Jadi:
agent = create_agent("token-anda-di-sini", config)
```

Kemudian jalankan:
```bash
python test.py
```

Hasilnya:
```
✅ Success: The current directory contains 22 items...
```

---

## 📚 Contoh Penggunaan

### Contoh 1: List Direktori

```python
from syntax.tools.agent import create_agent, AgentConfig

config = AgentConfig(verbose=True)
agent = create_agent("YOUR_TOKEN", config)

result = agent.run_agentic_loop("List files in current directory")

if result["success"]:
    print(f"✅ Hasil: {result['final_output']}")
```

**Output:**
```
✅ Hasil: The current directory contains 22 items:
- directories: .cache, .git, .local, .pythonlibs, attached_assets, examples, syntax
- files: README.md, test.py, pyproject.toml, ...
```

### Contoh 2: Baca File

```python
result = agent.run_agentic_loop("Read file test.py and tell me what it does")
print(result['final_output'])
```

### Contoh 3: Cari Pola di File

```python
result = agent.run_agentic_loop("Search for 'import' in all python files")
print(result['final_output'])
```

### Contoh 4: Jalankan Perintah Shell

```python
result = agent.run_agentic_loop("Execute: python test.py and show output")
print(result['final_output'])
```

---

## 🏗️ Arsitektur Sistem

### Alur Kerja (Flow)

```
┌─────────────────────┐
│   Input Manusia     │
│  (Bahasa Natural)   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Agent Orchestrator│
│  (Memahami perintah)│
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   DeepSeek AI API   │
│ (Chat Completion)   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Tool Call Parser   │
│ (Parse JSON response)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Tool Executor     │
│ (Jalankan perintah) │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Hasil Eksekusi    │
│  (Output dari tool) │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Feedback ke DeepSeek
│  (Iterasi jika perlu)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Jawaban Final     │
│  (Hasil untuk user) │
└─────────────────────┘
```

### Komponen Utama

**1. `syntax/tools/agent.py`** - Orkestrasi Agent
- Mengelola loop agentic (perulangan AI)
- Menangani error dan retry
- Maintain conversation history

**2. `syntax/ai/deepseek.py`** - API Client
- Koneksi ke DeepSeek API
- Solve POW (Proof of Work) challenge
- Session management & message threading

**3. `syntax/ai/response_parser.py`** - Parser Response
- Extract text dari Server-Sent Events
- Handle fragment-based updates
- Bersihkan output

**4. `syntax/ai/tool_call_parser.py`** - JSON Validator
- Parse JSON dari response
- Validasi struktur tool call
- Fallback extraction

**5. `syntax/tools/executor.py`** - Tool Executor
- Jalankan semua tools (11 tools)
- Return structured results

---

## ⚙️ Konfigurasi

### AgentConfig

```python
from syntax.tools.agent import create_agent, AgentConfig

config = AgentConfig(
    verbose=True,           # ✅ Tampilkan semua proses
    debug=True,             # ✅ Tampilkan response penuh
    max_iterations=10,      # Max perulangan (default: 5)
    max_retry_on_json_error=3,   # Retry jika JSON error
    max_retry_on_tool_error=2    # Retry jika tool error
)

agent = create_agent("TOKEN", config)
```

### Options

| Parameter | Tipe | Default | Penjelasan |
|-----------|------|---------|-----------|
| `verbose` | bool | True | Tampilkan progress detail |
| `debug` | bool | False | Tampilkan full response |
| `max_iterations` | int | 10 | Max loop iteration |
| `max_retry_on_json_error` | int | 3 | Berapa kali retry JSON |
| `max_retry_on_tool_error` | int | 2 | Berapa kali retry tool |
| `system_prompt_override` | str | None | Custom system prompt |

---

## 📖 Dokumentasi Lengkap

### Deepseek Client (Komunikasi dengan API)

```python
from syntax.ai.deepseek import Deepseek

# Buat client
chat = Deepseek("YOUR_TOKEN")

# Buat session DAHULU
session = chat.create_session()
print(f"Session ID: {session['session_id']}")

# Kirim pesan
response = chat.send_message(
    prompt="Pertanyaan Anda di sini",
    thinking_enabled=False,    # Enable AI thinking
    search_enabled=False       # Enable search
)

if response['success']:
    print(f"Message ID: {response['message_id']}")
    print(f"Response Data: {response['data']}")
```

### Response Parser (Ekstrak Text)

```python
from syntax.ai.response_parser import ResponseParser

# Parse response
parser = ResponseParser(response['data'])

# Dapatkan text
text = parser.get_text()
print(f"Response: {text}")

# Info summary
summary = parser.get_summary()
print(f"Total events: {summary['total_events']}")
print(f"Message ID: {summary['message_id']}")
```

### Tool Call Parser (Parse JSON)

```python
from syntax.ai.tool_call_parser import ToolCallParser

# Extract & validate
json_obj, error = ToolCallParser.parse_and_validate(response_text)

if json_obj:
    action = json_obj['action']
    if action == 'call':
        tool_name = json_obj['tool']
        tool_input = json_obj['input']
    elif action == 'final':
        output = json_obj['output']
else:
    print(f"Error: {error}")
```

---

## 🔄 Message Threading (Multi-turn Conversation)

Sistem ini bisa maintain conversation context dengan auto-threading:

```python
chat = Deepseek("TOKEN")
chat.create_session()

# Turn 1
response1 = chat.send_message("Siapa presiden Indonesia?")
print(response1['message_id'])  # e.g., 2

# Turn 2 - AUTO-THREAD ke Turn 1
response2 = chat.send_message(
    "Berapa lama dia menjabat?",
    use_last_message_as_parent=True  # ← Auto pakai message_id dari turn 1
)
print(response2['parent_message_id'])  # Will be 2 (dari turn 1)

# Turn 3 - AUTO-THREAD ke Turn 2
response3 = chat.send_message(
    "Apa program utamanya?",
    use_last_message_as_parent=True  # ← Auto pakai message_id dari turn 2
)
print(response3['parent_message_id'])  # Will be 4 (dari turn 2)
```

---

## 🐛 Troubleshooting

### ❌ Error: "Can't open file"
**Solusi:** Pastikan path file benar dan file exists.

### ❌ Error: "Invalid JSON"
**Solusi:** Sistem sudah auto-retry 3x. Jika masih error, coba:
- Ulang dengan pertanyaan yang lebih spesifik
- Gunakan `debug=True` untuk lihat response penuh

### ❌ Error: "POW solving failed"
**Solusi:** Pastikan library `wasmtime` sudah installed:
```bash
pip install wasmtime
```

### ❌ Error: "Token invalid"
**Solusi:** 
- Pastikan token benar
- Token mungkin sudah expired, buat token baru

### ❌ Response kosong
**Solusi:** 
- Coba pertanyaan yang lebih jelas
- Pastikan internet connection baik
- Check DeepSeek API status

---

## 📝 Catatan Penting

1. **Token Security**: Jangan share token Anda ke orang lain!
   - Gunakan environment variable atau `.env` file
   - Jangan commit token ke git

2. **API Rate Limit**: DeepSeek punya rate limit
   - Jangan spam requests
   - Tunggu antara requests jika perlu

3. **Tool Permissions**: Tools ini bisa:
   - Baca file apapun di folder accessible
   - Jalankan perintah shell
   - Hapus file
   - Hati-hati dengan powerful tools!

4. **Cost**: Jika DeepSeek pakai biaya:
   - Monitor penggunaan API
   - Set max_iterations yang masuk akal
   - Jangan jalankan untuk semua user tanpa kontrol

---

## 📂 Struktur Folder

```
workspace/
├── syntax/
│   ├── ai/                    # AI & API related
│   │   ├── deepseek.py        # API Client
│   │   ├── response_parser.py # Response ekstrak
│   │   └── tool_call_parser.py # JSON parse
│   └── tools/                 # Tools & execution
│       ├── agent.py           # Main orchestrator
│       ├── executor.py        # Tool executor
│       └── definitions.py     # Tool definitions
├── examples/                  # Contoh penggunaan
│   ├── agent_with_tools.py
│   └── full_agent_demo.py
├── test.py                    # Main test file
├── conversation_example.py    # Multi-turn example
└── README.md                  # File ini
```

---

## 🔧 Development

### Menambah Tool Baru

Edit `syntax/tools/definitions.py`:

```python
{
    "type": "function",
    "function": {
        "name": "nama_tool",
        "description": "Apa yang tool ini lakukan",
        "parameters": {
            "type": "object",
            "properties": {
                "param1": {
                    "type": "string",
                    "description": "Penjelasan param1"
                }
            },
            "required": ["param1"]
        }
    }
}
```

Kemudian edit `syntax/tools/executor.py` untuk implementasi.

### Modifikasi System Prompt

```python
custom_prompt = """Your are an AI assistant...
CUSTOM RULES HERE
"""

config = AgentConfig(system_prompt_override=custom_prompt)
agent = create_agent("TOKEN", config)
```

---

## 📞 Support

Jika ada pertanyaan atau masalah:

1. Lihat file contoh di `examples/`
2. Check `conversation_example.py` untuk multi-turn
3. Jalankan dengan `debug=True` untuk detail info

---

## 📜 Lisensi

Project ini adalah open source. Bebas digunakan sesuai kebutuhan.

---

## 🎉 Selesai!

Sekarang Anda siap menggunakan AI Agent dengan Tool Calling. Mulai dengan:

```bash
python test.py
```

Selamat mencoba! 🚀
