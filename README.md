# 🌊 LazyFlow AI

> **Your 100% Private, On-Device AI File Organizer & Productivity Suite**  
> Powered by **FastAPI** and local **Google Gemma 3** through **Ollama**.

---

## 🌟 What is LazyFlow AI?

Modern digital work is filled with friction: chaotic downloads folders, messy filenames like `final_v2_FINAL(1).pdf`, unread 40-page PDF reports, and endless emails hiding urgent deadlines.

Existing AI productivity tools send your personal files and sensitive work documents to third-party cloud servers. **LazyFlow AI** solves this with a privacy-first, on-device architecture:

- 🔒 **Zero Cloud Leaks**: All processing and AI inference runs 100% locally on your computer via **Ollama** and **Gemma 3**.
- 🛡️ **Guaranteed File Safety**: Automatic deletion is disabled in code. No file is ever moved or renamed without your explicit review and confirmation.
- ⚡ **Lightning Fast & Lightweight**: Zero external build chains required; starts in 1 click.

---

## 📸 Application Preview

### Dashboard
![LazyFlow AI Dashboard](screenshots/dashboard.png)

### File Organizer
![File Organizer](screenshots/file-organizer.png)

### Smart Renamer
![Smart Renamer](screenshots/smart-renamer.png)

### PDF Intelligence
![PDF Intelligence](screenshots/pdf-intelligence.png)

### Task Manager
![Task Manager](screenshots/task-manager.png)  

---

## 🎯 Core Features

### 1. 📁 Safe File Organizer
- **Smart Categorization**: Scans any folder you choose and groups files into intuitive categories (*Documents, Spreadsheets & Data, Images, Code, Audio/Video, Archives*).
- **Mandatory Preview Mode**: Simulates folder restructuring first so you see exactly what will move.
- **Collision Protection**: If a file already exists at the destination, LazyFlow automatically gives it a safe unique index (e.g., `report_safe_1.pdf`) so nothing is ever overwritten.

### 2. 📄 Local PDF Summarizer & Interactive Q&A
- **Instant Document Digest**: Extracts text locally with `pypdf` and uses Gemma 3 to produce:
  - 📌 **Executive Overview**
  - 🔑 **Key Takeaways & Findings**
  - 📊 **Notable Figures & Data**
  - ⚡ **Action Items & Next Steps**
- **Document Chat**: Ask follow-up questions directly against your PDF (*e.g., "What was the budget for Q3?"*).

### 3. ⏱️ Task & Deadline Extractor
- Paste unstructured meeting notes, emails, or project briefs.
- Gemma 3 automatically parses:
  - Action items & deliverables
  - Explicit or inferred deadlines (*"Friday EOD", "Tomorrow 3 PM"*)
  - Priority levels (*High, Medium, Low*)
  - Assignees / owners
- Features an interactive checklist, one-click **Markdown copy**, and **CSV export**.

### 4. 🏷️ Smart Renamer & Folder Structurer
- **Cleans Messy Filenames**: Strips duplicate `Copy of`, `(1)`, `final_FINAL_v2`, and random URL symbols (`%20`).
- **Standardized Naming Schemes**: Choose between `snake_case`, `kebab-case`, `date_prefixed` (`YYYY-MM-DD_name`), or `Title_Case`.
- **Folder Architecture Recommendations**: Gemma 3 analyzes your collection of files and advises on how best to structure your folders.
- **Side-by-Side Diff Table**: Review and edit proposed names before applying.

### 5. 💬 Local AI Assistant
- Built-in chat interface with your local Gemma 3 model for productivity assistance, writing tips, or file taxonomy design.

---

## 🛡️ Safety Guardrails

| Rule | Enforcement in LazyFlow AI |
|---|---|
| **Never Delete Files** | Deletion is permanently disabled in the backend codebase. |
| **No Unapproved Operations** | Moving or renaming requires explicit review and clicking "Approve". |
| **Zero Overwrites** | Collision detection assigns safe unique names if conflicts exist. |
| **Restricted Folder Access** | Only accesses paths explicitly provided by you. Drive root & Windows directories are blocked. |
| **100% Offline AI** | All inference is handled by local Ollama (`http://127.0.0.1:11434`). No network data transmission. |

---

## 🚀 Quick Start (Beginner Friendly)

### 1. Prerequisites
- **Python**: 3.9 or higher (tested on Python 3.15).
- **Ollama**: Installed with Gemma 3:
  ```bash
  ollama run gemma3:1b
  ```
  *(Or `ollama run gemma3:latest` for deeper reasoning)*

### 2. Install Python Dependencies
Open your terminal in the `lazyflow-ai` folder and run:
```bash
pip install -r requirements.txt
```

### 3. Launch LazyFlow AI
Run the 1-click startup script:
```bash
python run.py
```
LazyFlow AI will verify Ollama, check for Gemma 3, and automatically open your web browser at:
👉 **`http://127.0.0.1:8000`**

---

## 🧪 Testing with Sample Files

LazyFlow AI comes with preloaded test data so you can try all features instantly:
- In the **File Organizer** or **Smart Renamer** tab, click **"Try Sample Folder"** to load `sample_data/sample_messy_folder`.
- In the **PDF Summarizer** tab, click **"Try Sample Roadmap PDF"** to test document analysis.
- In the **Task Extractor** tab, click **"Load Sample Meeting Notes"** to extract action items.

To run the automated unit and integration tests:
```bash
python -m unittest discover -s tests
```
*(All 13 tests should pass in under 2 seconds!)*

---

## 📂 Project Architecture

```
lazyflow-ai/
├── backend/
│   ├── app.py                 # FastAPI REST API & static file hosting
│   ├── config.py              # Configuration & safety settings
│   ├── file_organizer.py      # Folder scanner, preview, safe file moves
│   ├── ollama_client.py       # Local Ollama & Gemma 3 client
│   ├── pdf_summarizer.py      # Local PDF extraction & structured summary
│   ├── smart_namer.py         # Naming cleaner & folder layout recommender
│   └── task_extractor.py      # Unstructured text to tasks & deadlines parser
├── frontend/
│   ├── css/
│   │   └── styles.css         # Modern dark glassmorphic styling
│   ├── js/
│   │   └── app.js             # Interactive controller & API communication
│   └── index.html             # Clean responsive dashboard
├── sample_data/
│   ├── sample_messy_folder/   # Test files with messy names
│   ├── sample_meeting_notes.txt
│   └── sample_project_roadmap.pdf
├── tests/
│   ├── test_core.py           # Safety, organizer, and naming unit tests
│   └── test_api.py            # FastAPI REST endpoints integration tests
├── requirements.txt           # Python dependencies
├── run.py                     # 1-click launch script
└── README.md                  # Project documentation
```

---

## 🏆 Hackathon Notes
LazyFlow AI was built as an open-source local productivity application demonstrating:
- Practical on-device AI for knowledge workers.
- Zero-cloud data sovereignty.
- Deterministic safety guardrails combined with generative intelligence.
