# 🎓 Panduan Pemula: DeepSeek AI Agent

Apakah Anda baru pertama kali pakai Python dan AI? Tidak masalah! File ini akan menjelaskan semuanya dengan bahasa yang mudah dimengerti.

---

## 🤔 Apa Itu Project Ini?

Bayangkan Anda punya **asisten AI pribadi** yang bisa:
- Membaca file di komputer Anda
- Membuat file baru
- Menjalankan perintah di terminal
- Mencari informasi di folder
- Dan banyak lagi!

Asisten ini **mengerti bahasa manusia**, jadi Anda bisa bicara dalam bahasa Indonesia biasa.

**Contoh:**
```
Anda: "Berapa jumlah file Python di folder ini?"
AI:   "Ada 5 file Python: test.py, agent.py, ..."
```

---

## 🎬 Mulai Dari Nol

### Langkah 1: Pastikan Python Installed

Buka terminal/command prompt dan ketik:
```bash
python3 --version
```

Jika muncul versi (contoh: `Python 3.11.0`), berarti sudah installed. Jika tidak, download dari https://python.org.

### Langkah 2: Get DeepSeek Token

1. Buka browser, pergi ke https://deepseek.com
2. Login atau daftar akun baru
3. Cari menu "API" atau "Settings"
4. Copy "Bearer Token" atau "API Key"
5. Simpan di tempat aman (jangan share!)

**Contoh token:**
```
IUC6dYWimldIolaDbB3hvtlUnWnmhPN8U6UuwfOIdkvYFFmKOk2oMUJ9wAlla221
```

### Langkah 3: Setup Project

Clone atau download project ini, kemudian buka file `test.py`:

```python
# Cari baris ini:
agent = create_agent("IUC6dYWimldIolaDbB3hvtlUnWnmhPN8U6UuwfOIdkvYFFmKOk2oMUJ9wAlla221", config)

# Ganti dengan token Anda:
agent = create_agent("TOKEN_ANDA_DI_SINI", config)
```

### Langkah 4: Jalankan!

Buka terminal dan ketik:
```bash
python test.py
```

Tunggu beberapa detik... Jika berhasil, akan muncul:
```
✅ Success: The current directory contains 22 items...
```

**Selamat! Anda berhasil!** 🎉

---

## 💡 Contoh Sederhana

Saya akan tunjukkan 5 contoh simple yang bisa Anda coba.

### Contoh 1: Tanya AI tentang Folder

**File:** `test_example1.py`

```python
from syntax.tools.agent import create_agent, AgentConfig

# Setup
config = AgentConfig(verbose=True)
agent = create_agent("TOKEN_ANDA", config)

# Tanya AI
result = agent.run_agentic_loop("Apa saja file di folder current?")

# Print hasil
if result["success"]:
    print("\n📌 JAWABAN AI:")
    print(result['final_output'])
else:
    print("❌ Gagal:", result['error'])
```

**Jalankan:**
```bash
python test_example1.py
```

**Output:**
```
📌 JAWABAN AI:
The current directory contains 22 items:
- directories: .cache, .git, examples, syntax, attached_assets, .local, .pythonlibs
- files: README.md, test.py, pyproject.toml, ...
```

### Contoh 2: Suruh AI Baca File

**File:** `test_example2.py`

```python
from syntax.tools.agent import create_agent, AgentConfig

config = AgentConfig(verbose=False)  # Jangan tampilkan proses detail
agent = create_agent("TOKEN_ANDA", config)

result = agent.run_agentic_loop("Read file pyproject.toml and tell me what Python version is required")

if result["success"]:
    print("✅ Hasil:")
    print(result['final_output'])
```

**Output:**
```
✅ Hasil:
The pyproject.toml file requires Python >=3.11. It depends on requests and wasmtime packages.
```

### Contoh 3: Suruh AI Cari Sesuatu

**File:** `test_example3.py`

```python
from syntax.tools.agent import create_agent, AgentConfig

config = AgentConfig(verbose=False)
agent = create_agent("TOKEN_ANDA", config)

result = agent.run_agentic_loop("Search for all Python files and list them")

if result["success"]:
    print("🔍 File Python yang ditemukan:")
    print(result['final_output'])
```

### Contoh 4: Suruh AI Count Lines

**File:** `test_example4.py`

```python
from syntax.tools.agent import create_agent, AgentConfig

config = AgentConfig(verbose=False)
agent = create_agent("TOKEN_ANDA", config)

result = agent.run_agentic_loop("Read test.py file and tell me how many lines it has")

if result["success"]:
    print("📊 Line Count:")
    print(result['final_output'])
```

### Contoh 5: Suruh AI Jalankan Command

**File:** `test_example5.py`

```python
from syntax.tools.agent import create_agent, AgentConfig

config = AgentConfig(verbose=False)
agent = create_agent("TOKEN_ANDA", config)

result = agent.run_agentic_loop("Execute shell command: ls -la and show me the output")

if result["success"]:
    print("🖥️ Command Output:")
    print(result['final_output'])
```

---

## 🛠️ Tools yang Bisa Digunakan (Penjelasan Sederhana)

Ini adalah 11 "alat" yang bisa AI gunakan:

### 1. 📖 read_file
**Apa:** Baca isi file
**Contoh:** "Baca file README.md"

### 2. ✍️ write_file
**Apa:** Bikin file baru atau ubah file
**Contoh:** "Bikin file baru bernama test.txt berisi 'Hello World'"

### 3. 🖥️ execute_shell
**Apa:** Jalankan perintah terminal
**Contoh:** "Jalankan: mkdir newfolder"

### 4. 📁 list_directory
**Apa:** Lihat semua file dan folder di satu tempat
**Contoh:** "Apa saja file di folder current?"

### 5. 🔍 search_files
**Apa:** Cari kata/pola dalam file
**Contoh:** "Cari kata 'import' di semua file Python"

### 6. 📋 copy_file
**Apa:** Copy/duplikasi file atau folder
**Contoh:** "Copy folder syntax ke backup_syntax"

### 7. 🗑️ delete_file
**Apa:** Hapus file atau folder
**Contoh:** "Hapus file test.txt"
⚠️ **Hati-hati!** Ini permanen!

### 8. 🌳 git_status
**Apa:** Lihat perubahan di git
**Contoh:** "Apa file yang belum di-commit?"

### 9. 💾 git_commit
**Apa:** Save perubahan di git
**Contoh:** "Commit dengan pesan 'fix bug'"

### 10. 🌐 http_request
**Apa:** Send request ke website/API
**Contoh:** "GET request ke https://api.example.com/data"

### 11. 🔑 get_env
**Apa:** Baca environment variable
**Contoh:** "Apa nilai dari API_KEY?"

---

## ❓ FAQ (Pertanyaan Umum)

### Q: Apakah aman?
**A:** Saat ini hanya untuk localhost/development. Untuk production, harus:
- Gunakan proper authentication
- Rate limiting
- Audit logging
- Permission control

### Q: Bisa offline?
**A:** Tidak. Harus connect ke internet karena butuh API DeepSeek.

### Q: Token saya ketahuan, gimana?
**A:** Segera generate token baru di dashboard DeepSeek.

### Q: Bisa customize sistem prompt?
**A:** Ya! Edit `syntax/tools/agent.py` atau gunakan `system_prompt_override`:

```python
custom_prompt = """You are a helpful assistant yang fokus pada Python programming.
Always respond in Indonesian.
"""

config = AgentConfig(system_prompt_override=custom_prompt)
agent = create_agent("TOKEN", config)
```

### Q: Berapa cost API?
**A:** Tergantung pricing DeepSeek. Check dashboard untuk details.

### Q: Bisa set batasan request?
**A:** Ya, set `max_iterations`:

```python
config = AgentConfig(max_iterations=3)  # Maksimal 3 kali iterasi
```

### Q: Response terlalu lama?
**A:** Normal, API butuh waktu. Untuk production bisa:
- Gunakan async/await
- Set timeout
- Implement caching

---

## 🎯 Tips & Tricks

### 1. Gunakan Pertanyaan yang Jelas

❌ Tidak jelas:
```
"Fix the code"
```

✅ Jelas:
```
"Read file test.py and check for Python syntax errors"
```

### 2. Break Down Complex Tasks

❌ Rumit:
```
"Analyze all Python files, find bugs, fix them, and create a report"
```

✅ Lebih baik:
```
# Task 1
"List all Python files in this directory"

# Task 2
"Read file syntax/tools/agent.py"

# Task 3
"Check for syntax errors"
```

### 3. Save Results

```python
result = agent.run_agentic_loop("Your question")

# Save ke file
with open("result.txt", "w") as f:
    f.write(result['final_output'])

print("✅ Saved to result.txt")
```

### 4. Catch Errors Properly

```python
result = agent.run_agentic_loop("Your question")

if result["success"]:
    print("✅ Success:", result['final_output'])
else:
    print("❌ Error:", result['error'])
    
    # Show iterations for debugging
    for iteration in result['iterations']:
        print(f"Iteration {iteration['iteration']}: {iteration['action']}")
```

### 5. Debug Mode

Jika ada masalah, gunakan debug:

```python
config = AgentConfig(
    verbose=True,   # Tampilkan semua proses
    debug=True      # Tampilkan full response
)
```

---

## 🚨 Common Errors & Solutions

### Error 1: "Can't open file"
```
❌ Error: FileNotFoundError: No such file or directory 'config.py'
```

**Solusi:** File tidak ditemukan. Check path-nya:
```python
# Pastikan path benar
result = agent.run_agentic_loop("Read ./syntax/tools/agent.py")
```

### Error 2: "Invalid token"
```
❌ Error: Unauthorized - Invalid token
```

**Solusi:** Token salah atau expired
- Check ulang token Anda
- Buat token baru di dashboard DeepSeek

### Error 3: "JSON parse error"
```
❌ Error: Failed to parse response: Missing required field 'action'
```

**Solusi:** AI response invalid (sudah auto-retry 3x)
- Coba ulang dengan pertanyaan lebih spesifik
- Enable debug mode untuk lihat response

### Error 4: "POW solving failed"
```
❌ Error: Failed to solve POW challenge
```

**Solusi:** Library wasmtime tidak installed
```bash
pip install wasmtime
```

---

## 📚 Mau Belajar Lebih Lanjut?

### File yang Wajib Dibaca

1. **README.md** - Dokumentasi lengkap
2. **conversation_example.py** - Contoh multi-turn conversation
3. **examples/agent_with_tools.py** - Contoh penggunaan tools

### Baca Source Code

Untuk mengerti cara kerja, baca:
1. `syntax/tools/agent.py` - Main logic
2. `syntax/ai/deepseek.py` - API communication
3. `syntax/tools/executor.py` - Tool execution

### Konsep Penting

- **Tool Calling:** AI decide tool mana yang pakai
- **Agentic Loop:** Repeat action sampai selesai
- **Message Threading:** Maintain conversation context
- **JSON Parsing:** Extract structured data dari response

---

## 🎉 Sekarang Anda Siap!

Mari mulai dengan:

```bash
# Setup
python3 test.py

# Atau coba contoh
python3 test_example1.py
```

Jika ada pertanyaan, baca:
- **README.md** untuk dokumentasi full
- **conversation_example.py** untuk advanced usage

Selamat belajar dan bersenang-senanglah dengan AI! 🚀

---

**Catatan:** Pastikan selalu hati-hati dengan tools yang powerful seperti `delete_file` dan `execute_shell`. Jangan biarkan AI jalankan command yang berbahaya!
