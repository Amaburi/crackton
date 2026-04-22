# 🔓 Crackton

**Crackton** is a high-performance, multi-core password recovery tool built with Python. It demonstrates advanced concepts like **Multiprocessing**, **Memory Mapping (mmap)**, and **Rule-Based Mutation** to crack hashes efficiently while maintaining a professional Terminal User Interface (TUI).

---

## 🏗️ Architecture Overview

### 1. Multi-Core Engine
To bypass Python's Global Interpreter Lock (GIL), Crackton uses the `multiprocessing` module to distribute the computational load across all available CPU cores.
- **Worker Processes:** Pure computational loops that hash and compare words.
- **IPC:** Uses shared Events and Queues for instant reporting of found passwords.

### 2. Intelligent Wordlist Handling
- **mmap (Memory Mapping):** Instead of loading massive files into RAM, Crackton maps wordlists directly to memory. This allows multiple processes to access the same data without duplicating memory usage.
- **Chunking:** Words are streamed to workers in optimized blocks to minimize communication overhead.

### 3. Mutation Rule Engine
Implementation of standard mutation rules to catch complex passwords:
- **Case Swapping:** `admin` -> `Admin`, `ADMIN`, `aDmIn`
- **L33t Speak:** `e` -> `3`, `a` -> `4`, `o` -> `0`, etc.
- **Appending/Prepending:** Adding common digits (123) or symbols (!).
- **Reversing:** `password` -> `drowssap`.

---

## 🛠️ Features
- ✅ **Auto-Detection:** Automatically identifies MD5, SHA-1, SHA-256, and Bcrypt signatures.
- ✅ **Premium TUI:** Beautiful dashboard powered by `rich` with live speed (H/s) and progress tracking.
- ✅ **Checkpoint System:** Automatically saves progress. If interrupted, resume exactly where you left off.
- ✅ **High Performance:** Designed to squeeze every bit of power from your CPU.

---

## 🚀 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd crackton
   ```

2. **Setup Virtual Environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 📂 Usage

To start a recovery attack, run `main.py` with the target hash and the path to your wordlist:

```bash
python3 main.py <target_hash> <path_to_wordlist>
```

### Example:
```bash
python3 main.py 21232f297a57a5a743894a0e4a801fc3 test_wordlist.txt
```

> [!TIP]
> **Wordlists:** For real-world usage, it is highly recommended to use professional wordlists like `rockyou.txt` or specialized dictionaries. Feel free to add your own `.txt` wordlists to the project directory!

---

## 📂 Project Structure
```text
crackton/
├── main.py                # Main entry & CLI management
├── core/
│   ├── hasher.py          # Hashing logic (MD5, SHA, Bcrypt)
│   ├── processor.py       # Multiprocessing & worker logic
│   └── rules.py           # Mutation engine
├── ui/
│   └── dashboard.py       # Rich TUI implementation
├── utils/
│   ├── detector.py        # Signature detection
│   └── checkpoint.py      # Persistence (save/resume)
└── requirements.txt       # rich, bcrypt
```

---

## ⚠️ Disclaimer
This tool is for **educational and ethical security testing purposes only**. Never use this tool on systems or data you do not have explicit permission to test.
