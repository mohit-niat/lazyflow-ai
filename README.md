# 🌊 LazyFlow AI

> **Your Local AI-Powered File Organizer & Productivity Suite**  
> Powered by **FastAPI**, **Ollama**, and the local **Gemma 3** model.

---

## 🌟 What is LazyFlow AI?

Modern digital work is filled with friction: chaotic downloads folders, messy filenames like `final_v2_FINAL(1).pdf`, lengthy PDF reports, and endless meeting notes hiding important tasks.

**LazyFlow AI** is a local-first productivity application designed to simplify everyday digital workflows using locally running AI models.

Instead of switching between multiple tools, LazyFlow AI brings file organization, document summarization, task extraction, and other productivity utilities together in one dashboard.

Its AI functionality uses **Ollama and Gemma 3** to process supported tasks locally on your computer.

### Why LazyFlow AI?

- 🔒 **Local AI Processing:** AI inference is designed to run locally through Ollama.
- 🛡️ **Safer File Operations:** File movements and renaming include preview and approval workflows.
- ⚡ **All-in-One Dashboard:** Multiple productivity utilities in one application.
- 🧠 **AI-Powered Assistance:** Uses a locally running language model for supported productivity tasks.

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


## 🎯 Core Features

### 1. 📁 Safe File Organizer

- **Smart Categorization:** Scans selected folders and groups files into categories such as Documents, Spreadsheets, Images, Code, Audio/Video, and Archives.
- **Preview Mode:** Shows proposed folder restructuring before applying changes.
- **Collision Protection:** If a file already exists at the destination, LazyFlow assigns a safe unique filename instead of overwriting it.
- **User Approval:** Review proposed file movements before applying them.

### 2. 📄 Local PDF Summarizer & Interactive Q&A

- **Document Summarization:** Extracts PDF text locally using `pypdf` and generates structured summaries using Gemma 3.
- **Structured Insights:** Summaries can include:
  - 📌 Executive Overview
  - 🔑 Key Takeaways & Findings
  - 📊 Notable Figures & Data
  - ⚡ Action Items & Next Steps
- **Document Chat:** Ask follow-up questions about the uploaded PDF using its extracted content.

### 3. ⏱️ Task & Deadline Extractor

- Paste unstructured meeting notes, emails, or project briefs.
- Uses Gemma 3 to identify actionable tasks and relevant details.
- Extracts available information such as:
  - Action items and deliverables
  - Deadlines
  - Priority levels
  - Assignees or owners
- Includes an interactive checklist, Markdown copying, and CSV export.

### 4. 🏷️ Smart Renamer & Folder Structurer

- **Cleans Messy Filenames:** Improves filenames containing duplicate copy labels, version numbers, and unnecessary symbols.
- **Standardized Naming Schemes:** Supports:
  - `snake_case`
  - `kebab_case`
  - `date_prefixed`
  - `title_case`
- **Folder Structure Recommendations:** Provides suggestions for organizing file collections.
- **Side-by-Side Preview:** Review and edit suggested filenames before applying changes.

### 5. 💬 Local AI Assistant

- Built-in chat interface powered by your locally running Gemma 3 model.
- Helps with productivity-related questions, writing assistance, and general tasks.

### 6. 🔎 Additional Productivity Tools

- Meeting Notes Analysis
- File Search
- Automation Rules
- Activity History
- Analytics Dashboard

---

## 🛡️ Safety & Privacy

LazyFlow AI includes several safeguards for local file operations.

| Safety Feature | Implementation |
|---|---|
| File Deletion | No automatic file deletion functionality is provided by the File Organizer. |
| User Approval | File movements and renaming use preview-and-approval workflows. |
| Collision Protection | Existing destination files are protected through unique filename handling. |
| Folder Validation | Selected folders are validated, with protections against certain restricted system paths. |
| Local AI Inference | AI requests are sent to the local Ollama service. |

**Important privacy notes:**

- AI inference is designed to run locally through Ollama at `http://127.0.0.1:11434`.
- The frontend currently uses external CDN resources for some libraries. An internet connection may therefore be needed to load those resources.
- Local AI processing does not mean the entire application is completely disconnected from the internet.
- The application is intended for local use. Additional security hardening is recommended before exposing it to other computers or the public internet.

Always keep backups of important files before performing file operations.

---

## 🚀 Quick Start (Beginner Friendly)

### 1. Prerequisites

- **Python:** Python 3.9 or higher. Developed and tested in the current development environment using Python 3.15.1.
- **Ollama:** Installed on your computer.
- **Gemma 3:** Downloaded through Ollama.

Download the model using:

```bash
ollama pull gemma3:1b
```

### 2. Install Python Dependencies

Open your terminal inside the `lazyflow-ai` project folder and run:

```bash
pip install -r requirements.txt
```

### 3. Launch LazyFlow AI

Run:

```bash
python run.py
```

The application starts its local server.

Open your browser and visit:

👉 **http://127.0.0.1:8000**

Make sure Ollama is running when using AI-powered features.

---

## 🧪 Testing with Sample Files

LazyFlow AI includes sample data to help explore its functionality.

- **File Organizer / Smart Renamer:** Try the sample folder at `sample_data/sample_messy_folder`.
- **PDF Summarizer:** Try `sample_data/sample_project_roadmap.pdf`.
- **Task Extractor:** Try `sample_data/sample_meeting_notes.txt`.

### Running Automated Tests

Run the test suite using:

```bash
python -m pytest tests/
```

**Latest reported test results during development:**

- Total tests: 60
- Passed: 56
- Skipped: 4
- Failed: 0

Some tests are skipped because Windows symlink permissions are unavailable or optional live Ollama integration testing is not enabled.

Test results may vary depending on your environment.

---

## 📂 Project Architecture

```text
lazyflow-ai/
│
├── backend/
│   ├── app.py                 # FastAPI REST API & static file hosting
│   ├── config.py              # Configuration & safety settings
│   ├── file_organizer.py      # Folder scanning and safe file movements
│   ├── ollama_client.py       # Local Ollama & Gemma 3 client
│   ├── pdf_summarizer.py      # PDF extraction and summarization
│   ├── smart_namer.py         # Filename cleaning and suggestions
│   └── task_extractor.py      # Text-to-task extraction
│
├── frontend/
│   ├── css/
│   │   └── styles.css         # Application styling
│   ├── js/
│   │   └── app.js             # Frontend interactions and API communication
│   └── index.html             # Main dashboard
│
├── sample_data/
│   ├── sample_messy_folder/
│   ├── sample_meeting_notes.txt
│   └── sample_project_roadmap.pdf
│
├── tests/
│   ├── test_core.py           # Core functionality and safety tests
│   └── test_api.py            # API tests
│
├── requirements.txt           # Python dependencies
├── run.py                     # Application startup script
└── README.md                  # Project documentation
```

---

## 🚧 Future Improvements

- Improve semantic search capabilities.
- Introduce more advanced automation workflows.
- Improve document retrieval and contextual question answering.
- Expand automated testing and security protections.
- Improve offline asset availability and user experience.

---

## 🏆 Project Background

LazyFlow AI was developed as an open-source local productivity application to explore how locally running AI models can simplify everyday digital workflows.

The project demonstrates practical experience with:

- Python programming
- Backend development using FastAPI
- REST API integration
- Frontend development using HTML, CSS, and JavaScript
- Local AI model integration using Ollama
- File handling and validation
- Automated testing

It is also part of my learning journey in Artificial Intelligence and Computer Science.

---

## 👨‍💻 Author

**Mohit Soni**

First-Year B.Tech Computer Science and Engineering (AI) Student.

GitHub: [@mohit-niat](https://github.com/mohit-niat)

---

⭐ If you find this project interesting, consider giving the repository a star!
