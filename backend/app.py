"""
LazyFlow AI - FastAPI Application
Provides RESTful APIs for all LazyFlow AI modules and serves the web interface.
"""
from pathlib import Path
import shutil
import tempfile
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .config import BASE_DIR, FRONTEND_DIR, DEFAULT_MODEL
from .file_organizer import organizer
from .ollama_client import ollama
from .pdf_summarizer import pdf_summarizer
from .smart_namer import smart_namer
from .task_extractor import task_extractor

app = FastAPI(
    title="LazyFlow AI",
    description="Your local, privacy-first AI productivity and file management suite powered by Gemma 3.",
    version="1.0.0",
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# In-memory activity log for quick dashboard metrics
RECENT_ACTIVITIES: List[Dict[str, Any]] = [
    {
        "id": "act-init",
        "action": "System Ready",
        "detail": "LazyFlow AI initialized with local Gemma 3 via Ollama.",
        "timestamp": "Just now",
        "type": "system",
    }
]


# -----------------------------
# Request / Response Models

# -----------------------------
class FolderScanRequest(BaseModel):
    folder_path: str = Field(..., description="Absolute path of the folder to scan")
    recursive: bool = False


class OrganizerPreviewRequest(BaseModel):
    folder_path: str = Field(..., description="Absolute path of the folder to preview")
    structure_type: str = Field("by_category", description="'by_category' or 'by_extension'")


class OrganizerApplyRequest(BaseModel):
    folder_path: str
    approved_actions: List[Dict[str, Any]]


class TaskExtractRequest(BaseModel):
    text: str = Field(..., description="Unstructured notes, email, or meeting text")
    model: Optional[str] = None


class NamerAnalyzeRequest(BaseModel):
    folder_path: str
    convention: str = "snake_case"
    use_ai: bool = True
    model: Optional[str] = None


class NamerApplyRequest(BaseModel):
    folder_path: str
    approved_renames: List[Dict[str, str]]


class ChatRequest(BaseModel):
    messages: List[Dict[str, str]]
    model: Optional[str] = None
    temperature: float = 0.7


class PDFQuestionRequest(BaseModel):
    pdf_path: str
    question: str
    model: Optional[str] = None


class MeetingAnalyzeRequest(BaseModel):
    notes: str = Field(..., description="Raw meeting transcript or notes")
    model: Optional[str] = None


class SearchRequest(BaseModel):
    query: str = Field(..., description="Natural language search keywords")
    folder_path: str = Field(..., description="User-selected directory to search")


class AutomationRule(BaseModel):
    id: Optional[int] = None
    name: str
    condition_type: str = "extension"  # extension, name_contains, file_type
    condition_value: str
    action_type: str = "suggest_folder"  # suggest_folder, suggest_naming
    action_value: str
    enabled: bool = True



# -----------------------------
# API Endpoints
# -----------------------------

@app.get("/api/health")
def get_health() -> Dict[str, Any]:
    """Check backend and Ollama status."""
    ollama_ok = ollama.is_available()
    models = ollama.list_models() if ollama_ok else []
    model_names = [m["name"] for m in models]
    
    # Check if Gemma 3 is present
    has_gemma = any("gemma3" in name for name in model_names)

    return {
        "status": "online",
        "app_name": "LazyFlow AI",
        "ollama_connected": ollama_ok,
        "models_available": model_names,
        "gemma3_detected": has_gemma,
        "default_model": DEFAULT_MODEL,
        "safety_mode": "Strict (Confirmations Required, Deletion Disabled)",
    }


@app.get("/api/dashboard/stats")
def get_dashboard_stats() -> Dict[str, Any]:
    """Retrieve top-level statistics and recent activity for the dashboard."""
    ollama_ok = ollama.is_available()
    models = ollama.list_models() if ollama_ok else []
    
    return {
        "success": True,
        "ollama_connected": ollama_ok,
        "models_count": len(models),
        "active_model": DEFAULT_MODEL,
        "safety_mode": "Strict (100% Local)",
        "recent_activities": RECENT_ACTIVITIES[-10:],
    }



# --- Organizer Endpoints ---

@app.post("/api/organizer/scan")
def scan_folder_endpoint(req: FolderScanRequest):
    """Scan and categorize files in the selected folder."""
    res = organizer.scan_folder(req.folder_path, recursive=req.recursive)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error"))
    RECENT_ACTIVITIES.append({
        "id": f"act-task-{len(RECENT_ACTIVITIES)+1}",
        "action": "Extracted Action Items",
        "detail": f"Identified {res.get('total_tasks', 0)} tasks from text.",
        "timestamp": "Just now",
        "type": "task",
    })
    return res


@app.post("/api/organizer/preview")
def preview_organization_endpoint(req: OrganizerPreviewRequest):
    """Simulate file movement plan without modifying any files."""
    res = organizer.generate_preview(req.folder_path, structure_type=req.structure_type)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error"))
    RECENT_ACTIVITIES.append({
        "id": f"act-task-{len(RECENT_ACTIVITIES)+1}",
        "action": "Extracted Action Items",
        "detail": f"Identified {res.get('total_tasks', 0)} tasks from text.",
        "timestamp": "Just now",
        "type": "task",
    })
    return res


@app.post("/api/organizer/apply")
def apply_organization_endpoint(req: OrganizerApplyRequest):
    """Execute organization plan ONLY after explicit user confirmation."""
    if not req.approved_actions:
        raise HTTPException(status_code=400, detail="No approved actions provided.")
    res = organizer.apply_organization(req.folder_path, req.approved_actions)
    RECENT_ACTIVITIES.append({
        "id": f"act-org-{len(RECENT_ACTIVITIES)+1}",
        "action": "Organized Files",
        "detail": f"Safely moved {res.get('moved_count', 0)} files in {Path(req.folder_path).name}.",
        "timestamp": "Just now",
        "type": "organize",
    })
    return res


# --- PDF Summarizer Endpoints ---

@app.post("/api/pdf/upload-and-summarize")
async def upload_and_summarize_pdf(
    file: UploadFile = File(...),
    model: Optional[str] = Form(None),
):
    """Upload a PDF file, save it to a safe temporary path, and summarize it."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    temp_dir = Path(tempfile.gettempdir()) / "lazyflow_uploads"
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_path = temp_dir / file.filename

    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    res = pdf_summarizer.summarize(str(temp_path), model=model)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error"))
    
    # Include saved temporary path so follow-up Q&A can reference it
    res["saved_temp_path"] = str(temp_path)
    RECENT_ACTIVITIES.append({
        "id": f"act-pdf-{len(RECENT_ACTIVITIES)+1}",
        "action": "Summarized PDF",
        "detail": f"Processed {res.get('file_name', 'document')} ({res.get('total_pages', 1)} pages).",
        "timestamp": "Just now",
        "type": "pdf",
    })
    return res


@app.post("/api/pdf/summarize-path")
def summarize_pdf_by_path(
    pdf_path: str = Form(...),
    model: Optional[str] = Form(None),
):
    """Summarize a local PDF file already located on the user's computer."""
    res = pdf_summarizer.summarize(pdf_path, model=model)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error"))
    res["saved_temp_path"] = pdf_path
    RECENT_ACTIVITIES.append({
        "id": f"act-pdf-{len(RECENT_ACTIVITIES)+1}",
        "action": "Summarized PDF",
        "detail": f"Processed {res.get('file_name', 'document')} ({res.get('total_pages', 1)} pages).",
        "timestamp": "Just now",
        "type": "pdf",
    })
    return res


@app.post("/api/pdf/ask")
def ask_pdf_question(req: PDFQuestionRequest):
    """Ask a follow-up question on an extracted PDF."""
    res = pdf_summarizer.ask_question(req.pdf_path, req.question, model=req.model)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error"))
    return res


# --- Task Extractor Endpoint ---

@app.post("/api/tasks/extract")
def extract_tasks_endpoint(req: TaskExtractRequest):
    """Extract action items, deadlines, and priorities from text."""
    res = task_extractor.extract_tasks(req.text, model=req.model)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error"))
    RECENT_ACTIVITIES.append({
        "id": f"act-task-{len(RECENT_ACTIVITIES)+1}",
        "action": "Extracted Action Items",
        "detail": f"Identified {res.get('total_tasks', 0)} tasks from text.",
        "timestamp": "Just now",
        "type": "task",
    })
    return res


# --- Smart Namer Endpoints ---

@app.post("/api/namer/analyze")
def analyze_names_endpoint(req: NamerAnalyzeRequest):
    """Analyze folder filenames and recommend cleaner conventions + folder layout."""
    res = smart_namer.analyze_and_suggest_renames(
        req.folder_path,
        convention=req.convention,
        use_ai=req.use_ai,
        model=req.model,
    )
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error"))
    return res


@app.post("/api/namer/apply")
def apply_renames_endpoint(req: NamerApplyRequest):
    """Apply approved renaming suggestions safely with collision protection."""
    if not req.approved_renames:
        raise HTTPException(status_code=400, detail="No approved renames provided.")
    res = smart_namer.apply_renames(req.folder_path, req.approved_renames)
    RECENT_ACTIVITIES.append({
        "id": f"act-ren-{len(RECENT_ACTIVITIES)+1}",
        "action": "Renamed Files",
        "detail": f"Standardized {res.get('renamed_count', 0)} filenames.",
        "timestamp": "Just now",
        "type": "rename",
    })
    return res


# --- AI Assistant Chat Endpoint ---

@app.post("/api/chat")
def chat_endpoint(req: ChatRequest):
    """Chat with local Gemma 3 model for productivity assistance."""
    # Prepend system context if not present
    messages = list(req.messages)
    if not any(m.get("role") == "system" for m in messages):
        messages.insert(0, {
            "role": "system",
            "content": (
                "You are LazyFlow AI, a smart, polite, and helpful desktop productivity assistant. "
                "You help users manage workflows, organize files, write documents, and stay on top of deadlines. "
                "Keep answers concise, direct, and well-structured."
            )
        })

    res = ollama.chat(messages, model=req.model, temperature=req.temperature)
    if not res.get("success"):
        raise HTTPException(status_code=500, detail=res.get("error"))
    return res


AUTOMATION_RULES: List[Dict[str, Any]] = [
    {
        "id": 1,
        "name": "Archive Invoices & Receipts",
        "condition_type": "name_contains",
        "condition_value": "invoice",
        "action_type": "suggest_folder",
        "action_value": "Finance/Invoices",
        "enabled": True,
    },
    {
        "id": 2,
        "name": "Screenshots by Date",
        "condition_type": "extension",
        "condition_value": ".png",
        "action_type": "suggest_naming",
        "action_value": "date_prefixed",
        "enabled": True,
    },
    {
        "id": 3,
        "name": "Route PDF Reports",
        "condition_type": "extension",
        "condition_value": ".pdf",
        "action_type": "suggest_folder",
        "action_value": "Documents/Reports",
        "enabled": False,
    },
]


# --- Meeting Intelligence Endpoint ---

@app.post("/api/meetings/analyze")
def analyze_meeting_notes(req: MeetingAnalyzeRequest):
    """Deep analysis of meeting notes extracting summary, decisions, action items, and open questions."""
    if not req.notes.strip():
        raise HTTPException(status_code=400, detail="Meeting notes cannot be empty.")

    system_prompt = (
        "You are an expert executive secretary. Analyze the meeting notes and extract structured key takeaways. "
        "You MUST respond ONLY with a valid JSON object matching the requested schema. Do not add markdown or extra text."
    )
    prompt = f"""Analyze these meeting notes and extract:
1. "summary": A concise 2-3 sentence executive recap.
2. "decisions": A list of key agreements or decisions made.
3. "action_items": A list of objects with "task", "owner", and "deadline".
4. "unresolved_questions": A list of open questions or topics requiring follow-up.

Return this exact JSON structure:
{{
  "summary": "...",
  "decisions": ["..."],
  "action_items": [{{"task": "...", "owner": "...", "deadline": "..."}}],
  "unresolved_questions": ["..."]
}}

Meeting Notes:
\"\"\"
{req.notes.strip()}
\"\"\"
"""
    ai_res = ollama.generate(
        prompt=prompt,
        system=system_prompt,
        model=req.model,
        temperature=0.1,
        format_json=True,
    )

    if not ai_res.get("success"):
        raise HTTPException(status_code=500, detail=ai_res.get("error", "Failed to analyze meeting notes."))

    parsed = ollama.extract_json_from_text(ai_res.get("response", ""))
    if not parsed or not isinstance(parsed, dict):
        parsed = {
            "summary": ai_res.get("response", "")[:300],
            "decisions": ["Reviewed notes."],
            "action_items": [{"task": "Review full notes", "owner": "Team", "deadline": "As discussed"}],
            "unresolved_questions": [],
        }

    RECENT_ACTIVITIES.append({
        "id": f"act-meet-{len(RECENT_ACTIVITIES)+1}",
        "action": "Meeting Analyzed",
        "detail": f"Extracted {len(parsed.get('decisions', []))} decisions and {len(parsed.get('action_items', []))} action items.",
        "timestamp": "Just now",
        "type": "task",
    })

    return {
        "success": True,
        "original_notes": req.notes,
        "summary": parsed.get("summary", ""),
        "decisions": parsed.get("decisions", []),
        "action_items": parsed.get("action_items", []),
        "unresolved_questions": parsed.get("unresolved_questions", []),
        "model_used": ai_res.get("model", ""),
    }


# --- Semantic & Local File Search Endpoint ---

@app.post("/api/search")
def search_local_files(req: SearchRequest):
    """Search for natural language keywords and concepts within user-selected folder."""
    folder = Path(req.folder_path).resolve()
    if not folder.exists() or not folder.is_dir():
        raise HTTPException(status_code=400, detail="Invalid folder path.")

    query_terms = [t.lower() for t in req.query.strip().split() if len(t) > 2]
    if not query_terms:
        query_terms = [req.query.strip().lower()]

    results = []
    supported_text_exts = {".txt", ".md", ".py", ".json", ".csv", ".html", ".js"}

    # Search files non-recursively for safety and responsiveness
    for file_path in folder.glob("*"):
        if not file_path.is_file() or file_path.name.startswith("."):
            continue

        ext = file_path.suffix.lower()
        content = ""
        page_num = None

        try:
            if ext in supported_text_exts:
                if file_path.stat().st_size < 2 * 1024 * 1024:  # max 2MB text file
                    content = file_path.read_text(encoding="utf-8", errors="ignore")
            elif ext == ".pdf":
                if file_path.stat().st_size < 5 * 1024 * 1024:  # max 5MB PDF
                    pdf_data = pdf_summarizer.extract_text(str(file_path), max_pages=10)
                    if pdf_data.get("success"):
                        content = pdf_data.get("text", "")
                        page_num = 1
        except Exception:
            continue

        if not content:
            continue

        content_lower = content.lower()
        match_count = sum(content_lower.count(term) for term in query_terms)

        if match_count > 0 or req.query.lower() in file_path.name.lower():
            # Extract relevant snippet
            best_idx = -1
            for term in query_terms:
                idx = content_lower.find(term)
                if idx != -1:
                    best_idx = idx
                    break

            if best_idx != -1:
                start = max(0, best_idx - 60)
                end = min(len(content), best_idx + 140)
                excerpt = ("..." if start > 0 else "") + content[start:end].strip() + ("..." if end < len(content) else "")
            else:
                excerpt = content[:150].strip() + "..."

            results.append({
                "filename": file_path.name,
                "path": str(file_path),
                "extension": ext,
                "match_count": match_count,
                "page": page_num,
                "excerpt": excerpt,
                "reason": f"Matched {match_count} keyword occurrences in document text" if match_count > 0 else "Matched filename",
            })

    results.sort(key=lambda x: x["match_count"], reverse=True)

    return {
        "success": True,
        "query": req.query,
        "folder_path": str(folder),
        "total_results": len(results),
        "results": results[:20],
    }


# --- Automation Rules Endpoints ---

@app.get("/api/rules")
def get_automation_rules():
    """List defined automation rules."""
    return {"success": True, "rules": AUTOMATION_RULES}


@app.post("/api/rules")
def create_automation_rule(rule: AutomationRule):
    """Add a new automation rule."""
    new_id = max([r["id"] for r in AUTOMATION_RULES], default=0) + 1
    new_rule = {
        "id": new_id,
        "name": rule.name,
        "condition_type": rule.condition_type,
        "condition_value": rule.condition_value,
        "action_type": rule.action_type,
        "action_value": rule.action_value,
        "enabled": rule.enabled,
    }
    AUTOMATION_RULES.append(new_rule)
    return {"success": True, "rule": new_rule}


@app.post("/api/rules/{rule_id}/toggle")
def toggle_automation_rule(rule_id: int):
    """Enable or disable a rule."""
    for r in AUTOMATION_RULES:
        if r["id"] == rule_id:
            r["enabled"] = not r["enabled"]
            return {"success": True, "rule": r}
    raise HTTPException(status_code=404, detail="Rule not found.")


# --- History Endpoint ---

@app.get("/api/history")
def get_operation_history():
    """Retrieve complete operation and activity audit trail."""
    return {
        "success": True,
        "activities": RECENT_ACTIVITIES,
    }


# -----------------------------
# Frontend Static Files

# -----------------------------
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/")
    def serve_frontend():
        index_file = FRONTEND_DIR / "index.html"
        if index_file.exists():
            return FileResponse(index_file)
        return {"message": "LazyFlow AI backend is running. Frontend index.html not found."}
