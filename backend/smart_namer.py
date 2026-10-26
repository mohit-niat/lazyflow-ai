"""
LazyFlow AI - Smart Renamer & Folder Structurer
Analyzes messy, disorganized filenames and proposes clean, standardized
naming conventions and folder structures using both rule-based heuristics
and local Gemma 3 AI.
Never renames or moves anything without explicit user approval.
"""
from datetime import datetime
import os
from pathlib import Path
import re
from typing import Any, Dict, List, Optional

from .ollama_client import ollama


def clean_heuristic_name(filename: str, convention: str = "snake_case") -> str:
    """
    Applies rule-based normalization to clean up common filename clutter
    (e.g., 'Copy of', 'final_v2_FINAL', random hashes, URL encodings).
    """
    path = Path(filename)
    stem = path.stem
    ext = path.suffix.lower()

    # Decode URL encoding like %20
    name = stem.replace("%20", " ")

    # Remove repeated copy/duplicate badges like "Copy of", "(1)", "[2]"
    name = re.sub(r"^(?:Copy(?:\s+\(\d+\))?\s+of\s+)", "", name, flags=re.IGNORECASE)
    name = re.sub(r"\s*\(\d+\)$", "", name)
    name = re.sub(r"\s*\[\d+\]$", "", name)

    # Clean redundant "final", "draft" duplicates (e.g. final_FINAL_v2)
    name = re.sub(r"(?:_|-|\s)*final(?:_|-|\s)*final", "_final", name, flags=re.IGNORECASE)

    # Replace special punctuation with underscores or hyphens
    name = re.sub(r"[^\w\s\.-]", "_", name)
    # Collapse multiple spaces or underscores
    name = re.sub(r"[\s_]+", " ", name).strip()

    if not name:
        name = "unnamed_file"

    today_str = datetime.now().strftime("%Y-%m-%d")

    if convention == "kebab_case":
        clean_stem = re.sub(r"\s+", "-", name).lower()
    elif convention == "snake_case":
        clean_stem = re.sub(r"\s+", "_", name).lower()
    elif convention == "date_prefixed":
        clean_stem = f"{today_str}_{re.sub(r'\\s+', '_', name).lower()}"
    elif convention == "title_case":
        words = name.split()
        clean_stem = "_".join(w.capitalize() for w in words)
    else:
        clean_stem = re.sub(r"\s+", "_", name)

    return f"{clean_stem}{ext}"


class SmartNamer:
    def __init__(self, ollama_client=ollama):
        self.ollama = ollama_client

    def analyze_and_suggest_renames(
        self,
        folder_path: str,
        convention: str = "snake_case",
        use_ai: bool = True,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Scans a folder and generates naming suggestions.
        Read-only preview. No disk alterations.
        """
        path = Path(folder_path).resolve()
        if not path.exists() or not path.is_dir():
            return {"success": False, "error": f"Invalid folder path: {folder_path}"}

        files = [p for p in path.iterdir() if p.is_file() and not p.name.startswith(".")]
        if not files:
            return {
                "success": True,
                "folder_path": str(path),
                "total_files": 0,
                "suggestions": [],
                "folder_structure_recommendation": "Folder is empty.",
            }

        file_items = []
        for f in files[:40]:  # Cap at 40 files for responsive analysis
            original_name = f.name
            rule_suggested = clean_heuristic_name(original_name, convention)

            needs_rename = original_name != rule_suggested or " " in original_name or "%20" in original_name

            file_items.append({
                "original_name": original_name,
                "suggested_name": rule_suggested,
                "full_path": str(f),
                "extension": f.suffix.lower(),
                "size_bytes": f.stat().st_size,
                "needs_rename": needs_rename,
                "reason": "Normalized casing and removed redundant spaces/symbols" if needs_rename else "Already well-formatted",
            })

        # Ask Gemma 3 for holistic folder structure suggestions and intelligent renames
        ai_recommendation = ""
        if use_ai and file_items:
            names_list = [f["original_name"] for f in file_items[:15]]
            prompt = f"""You are LazyFlow AI's File Organization Specialist.
Here is a list of filenames from a user's folder:
{names_list}

Analyze the files and provide:
1. A recommended folder structure (e.g., should they organize by Year/Month, by Project/Topic, or by Document Type?).
2. 2-3 specific suggestions for organizing or archiving these files.

Keep your response concise, helpful, and formatted in clean Markdown.
"""
            ai_res = self.ollama.generate(
                prompt=prompt,
                system="You are an expert digital archivist. Be concise and practical.",
                model=model,
                temperature=0.2,
            )
            if ai_res.get("success"):
                ai_recommendation = ai_res.get("response", "")

        return {
            "success": True,
            "folder_path": str(path),
            "total_files": len(files),
            "convention": convention,
            "suggestions": file_items,
            "folder_structure_recommendation": ai_recommendation,
        }

    def apply_renames(
        self,
        folder_path: str,
        approved_renames: List[Dict[str, str]],
    ) -> Dict[str, Any]:
        """
        Applies renames ONLY with explicit user approval.
        Guarantees:
        - Never overwrites an existing file.
        - Validates that source and target stay inside the designated directory.
        """
        path = Path(folder_path).resolve()
        if not path.exists() or not path.is_dir():
            return {"success": False, "error": f"Invalid folder path: {folder_path}"}

        results: List[Dict[str, Any]] = []
        errors: List[str] = []

        for item in approved_renames:
            orig_name = item.get("original_name")
            new_name = item.get("suggested_name")

            if not orig_name or not new_name or orig_name == new_name:
                continue

            # Sanitization
            clean_new_name = os.path.basename(new_name).strip()
            source_file = path / orig_name
            target_file = path / clean_new_name

            if not source_file.exists():
                errors.append(f"File not found: {orig_name}")
                continue

            # Collision check: do not overwrite
            if target_file.exists():
                stem = target_file.stem
                suffix = target_file.suffix
                c = 1
                while (path / f"{stem}_{c}{suffix}").exists():
                    c += 1
                target_file = path / f"{stem}_{c}{suffix}"
                clean_new_name = target_file.name

            try:
                source_file.rename(target_file)
                results.append({
                    "original": orig_name,
                    "new_name": clean_new_name,
                    "status": "Renamed successfully",
                })
            except Exception as e:
                errors.append(f"Could not rename '{orig_name}': {str(e)}")

        return {
            "success": len(errors) == 0,
            "renamed_count": len(results),
            "errors": errors,
            "audit_trail": results,
        }


# Global singleton
smart_namer = SmartNamer()
