"""
LazyFlow AI - File Organizer
Safe, transparent folder scanning and categorization with mandatory preview.
Guarantees:
- Never deletes files.
- Never moves files without explicit user approval.
- Collision avoidance: will not overwrite existing destination files.
- Scans only user-selected local directories.
"""
from datetime import datetime
import os
from pathlib import Path
import shutil
from typing import Any, Dict, List, Optional

from .config import (
    FILE_CATEGORIES,
    get_category_for_extension,
    ENABLE_FILE_DELETION,
    REQUIRE_EXPLICIT_APPROVAL,
)


def format_file_size(size_bytes: int) -> str:
    """Format bytes into a readable string (KB, MB, GB)."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


class FileOrganizer:
    def __init__(self):
        # Explicit guardrail check
        if ENABLE_FILE_DELETION:
            raise RuntimeError("CRITICAL SAFETY ERROR: File deletion is strictly prohibited in LazyFlow AI.")

    def validate_folder(self, folder_path: str) -> Dict[str, Any]:
        """Validate if folder exists, is accessible, and safe to scan."""
        if not folder_path or not folder_path.strip():
            return {"valid": False, "error": "Folder path cannot be empty."}

        path = Path(folder_path.strip()).resolve()

        if not path.exists():
            return {"valid": False, "error": f"Folder does not exist: {path}"}
        if not path.is_dir():
            return {"valid": False, "error": f"Selected path is a file, not a folder: {path}"}

        # Prevent scanning dangerous root locations accidentally
        root_paths = [Path(os.environ.get("SystemDrive", "C:") + "\\").resolve()]
        if "windir" in os.environ:
            root_paths.append(Path(os.environ["windir"]).resolve())

        if path in root_paths or path.parent == path:
            return {
                "valid": False,
                "error": "Scanning drive root or Windows system directory is blocked for safety. Please select a specific folder (e.g. Documents, Downloads, or a project folder).",
            }

        return {"valid": True, "path": path}

    def scan_folder(self, folder_path: str, recursive: bool = False) -> Dict[str, Any]:
        """
        Scan a folder and return structured information about its files and categories.
        Read-only operation.
        """
        val = self.validate_folder(folder_path)
        if not val["valid"]:
            return {"success": False, "error": val["error"]}

        path: Path = val["path"]
        files_data: List[Dict[str, Any]] = []
        category_counts: Dict[str, int] = {cat: 0 for cat in FILE_CATEGORIES.keys()}
        category_counts["Other Files"] = 0
        total_size = 0

        try:
            # Gather files
            pattern_iter = path.rglob("*") if recursive else path.glob("*")
            for item in pattern_iter:
                # Skip subdirectories themselves; only catalog actual files
                if not item.is_file():
                    continue

                # Skip hidden / system files starting with '.'
                if item.name.startswith("."):
                    continue

                try:
                    stat = item.stat()
                    size = stat.st_size
                    total_size += size
                    ext = item.suffix.lower()
                    category = get_category_for_extension(ext)
                    category_counts[category] = category_counts.get(category, 0) + 1

                    modified_dt = datetime.fromtimestamp(stat.st_mtime)

                    files_data.append({
                        "name": item.name,
                        "relative_path": str(item.relative_to(path)),
                        "full_path": str(item.resolve()),
                        "size_bytes": size,
                        "size_formatted": format_file_size(size),
                        "extension": ext if ext else "(no extension)",
                        "category": category,
                        "modified_at": modified_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    })
                except (PermissionError, OSError):
                    # Gracefully skip files with permission restrictions
                    continue

            # Sort files by name
            files_data.sort(key=lambda x: x["name"].lower())

            # Only return categories that have at least 1 file
            active_categories = {k: v for k, v in category_counts.items() if v > 0}

            return {
                "success": True,
                "folder_path": str(path),
                "total_files": len(files_data),
                "total_size_bytes": total_size,
                "total_size_formatted": format_file_size(total_size),
                "categories": active_categories,
                "files": files_data,
            }

        except Exception as e:
            return {"success": False, "error": f"Failed to scan folder: {str(e)}"}

    def generate_preview(self, folder_path: str, structure_type: str = "by_category") -> Dict[str, Any]:
        """
        Simulate an organization plan.
        DOES NOT alter any files on disk. Returns proposed movements and detects potential conflicts.
        """
        scan_res = self.scan_folder(folder_path, recursive=False)
        if not scan_res.get("success"):
            return scan_res

        base_path = Path(folder_path).resolve()
        proposed_actions: List[Dict[str, Any]] = []

        for f in scan_res["files"]:
            orig_path = Path(f["full_path"])
            category = f["category"]

            # Proposed destination directory
            if structure_type == "by_category":
                dest_dir = base_path / category
            elif structure_type == "by_extension":
                ext_name = f["extension"].lstrip(".").upper() if f["extension"] != "(no extension)" else "NoExt"
                dest_dir = base_path / ext_name
            else:
                dest_dir = base_path / category

            dest_path = dest_dir / orig_path.name

            # Check if file is already in place
            is_already_organized = orig_path.parent == dest_dir

            # Conflict detection
            has_conflict = False
            resolved_dest_name = orig_path.name

            if dest_path.exists() and not is_already_organized:
                has_conflict = True
                # Propose a non-destructive unique name (e.g. file_1.ext)
                stem = orig_path.stem
                suffix = orig_path.suffix
                counter = 1
                while (dest_dir / f"{stem}_{counter}{suffix}").exists():
                    counter += 1
                resolved_dest_name = f"{stem}_{counter}{suffix}"
                dest_path = dest_dir / resolved_dest_name

            proposed_actions.append({
                "file_name": orig_path.name,
                "current_path": str(orig_path),
                "proposed_directory": str(dest_dir),
                "proposed_path": str(dest_path),
                "proposed_file_name": resolved_dest_name,
                "category": category,
                "size_formatted": f["size_formatted"],
                "already_organized": is_already_organized,
                "has_conflict": has_conflict,
                "conflict_resolution": f"Renamed to {resolved_dest_name} to avoid overwrite" if has_conflict else "None",
            })

        # Summary of moves
        moves_needed = [a for a in proposed_actions if not a["already_organized"]]

        return {
            "success": True,
            "folder_path": str(base_path),
            "structure_type": structure_type,
            "total_files": len(proposed_actions),
            "moves_planned": len(moves_needed),
            "already_in_place": len(proposed_actions) - len(moves_needed),
            "preview_actions": proposed_actions,
            "approval_required": True,
        }

    def apply_organization(self, folder_path: str, approved_actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Execute organization plan ONLY with explicit user approval.
        Applies collision protection and safety rules.
        """
        val = self.validate_folder(folder_path)
        if not val["valid"]:
            return {"success": False, "error": val["error"]}

        base_path = val["path"]
        executed_actions: List[Dict[str, Any]] = []
        errors: List[str] = []

        for action in approved_actions:
            current_path_str = action.get("current_path")
            proposed_path_str = action.get("proposed_path")

            if not current_path_str or not proposed_path_str:
                continue

            current_p = Path(current_path_str).resolve()
            dest_p = Path(proposed_path_str).resolve()

            # Safety check: make sure source is inside the selected folder
            try:
                current_p.relative_to(base_path)
            except ValueError:
                errors.append(f"Security: File {current_p} is outside allowed base directory {base_path}.")
                continue

            if not current_p.exists():
                errors.append(f"Source file not found: {current_p}")
                continue

            if current_p == dest_p:
                continue  # Already in place

            try:
                # Ensure destination folder exists
                dest_p.parent.mkdir(parents=True, exist_ok=True)

                # Never overwrite: If destination unexpectedly exists, find safe unique name
                if dest_p.exists():
                    stem = dest_p.stem
                    suffix = dest_p.suffix
                    idx = 1
                    while (dest_p.parent / f"{stem}_safe_{idx}{suffix}").exists():
                        idx += 1
                    dest_p = dest_p.parent / f"{stem}_safe_{idx}{suffix}"

                # Safe atomic move
                shutil.move(str(current_p), str(dest_p))

                executed_actions.append({
                    "original": str(current_p),
                    "new_location": str(dest_p),
                    "file_name": dest_p.name,
                    "status": "Moved safely",
                })
            except Exception as e:
                errors.append(f"Failed to move {current_p.name}: {str(e)}")

        return {
            "success": len(errors) == 0,
            "moved_count": len(executed_actions),
            "errors": errors,
            "audit_trail": executed_actions,
        }


# Global singleton
organizer = FileOrganizer()
