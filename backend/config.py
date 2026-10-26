"""
LazyFlow AI - Configuration
Central configuration for local AI settings, file rules, and safety controls.
"""
import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
SAMPLE_DATA_DIR = BASE_DIR / "sample_data"

# Ollama & Local AI Settings
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.getenv("LAZYFLOW_MODEL", "gemma3:1b")
ALTERNATIVE_MODEL = "gemma3:latest"
REQUEST_TIMEOUT_SECONDS = 90

# Safety Guardrails
ENABLE_FILE_DELETION = False  # NEVER allow automatic or requested file deletion
REQUIRE_EXPLICIT_APPROVAL = True  # All file moves or renames require preview & confirmation
ALLOWED_SAFE_OPERATIONS = {"preview", "move", "rename"}

# Standard File Categorization Rules
FILE_CATEGORIES = {
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".md", ".rtf", ".odt", ".epub", ".pptx", ".ppt"],
    "Spreadsheets & Data": [".xlsx", ".xls", ".csv", ".tsv", ".json", ".xml", ".parquet", ".sql"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".bmp", ".tiff", ".ico"],
    "Audio & Video": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".mp3", ".wav", ".flac", ".m4a", ".aac"],
    "Archives": [".zip", ".tar", ".gz", ".7z", ".rar", ".bz2"],
    "Code & Development": [".py", ".js", ".ts", ".html", ".css", ".jsx", ".tsx", ".cpp", ".c", ".java", ".rs", ".go", ".sh", ".bat", ".ps1"],
    "Executables & Installers": [".exe", ".msi", ".dmg", ".pkg"],
}

def get_category_for_extension(ext: str) -> str:
    """Return the friendly category name for a given file extension."""
    ext_lower = ext.lower().strip()
    for category, extensions in FILE_CATEGORIES.items():
        if ext_lower in extensions:
            return category
    return "Other Files"
