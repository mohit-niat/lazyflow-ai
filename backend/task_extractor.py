"""
LazyFlow AI - Task & Deadline Extractor
Uses local Gemma 3 via Ollama to intelligently parse freeform text (emails,
notes, transcripts, chats) and extract structured action items, deadlines,
and priority tags.
"""
from typing import Any, Dict, List, Optional
import json

from .ollama_client import ollama


class TaskExtractor:
    def __init__(self, ollama_client=ollama):
        self.ollama = ollama_client

    def extract_tasks(
        self,
        text: str,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Parses text and extracts actionable tasks with deadlines, assignees, and priorities.
        """
        if not text or not text.strip():
            return {"success": False, "error": "Please provide some text to extract tasks from."}

        system_instruction = (
            "You are an expert productivity assistant that extracts action items from notes, emails, and meetings. "
            "You MUST respond ONLY with a valid JSON object matching the requested schema. Do not add conversational text."
        )

        prompt = f"""Extract all action items, tasks, and deadlines from the text below.
Return a valid JSON object with this exact structure:
{{
  "summary": "1-2 sentence overview of the project or workload",
  "tasks": [
    {{
      "id": 1,
      "task": "Clear, imperative action description (e.g., 'Submit quarterly report')",
      "deadline": "Extracted or inferred deadline (e.g., 'Friday 5:00 PM', 'Oct 30', or 'Not specified')",
      "priority": "High" | "Medium" | "Low",
      "assignee": "Person or role responsible (or 'Unassigned')",
      "category": "e.g., Marketing, Engineering, Admin, Personal"
    }}
  ]
}}

If there are no tasks found, return {{"summary": "No actionable tasks detected.", "tasks": []}}.

Text to analyze:
\"\"\"
{text.strip()}
\"\"\"
"""

        ai_res = self.ollama.generate(
            prompt=prompt,
            system=system_instruction,
            model=model,
            temperature=0.1,
            format_json=True,
        )

        if not ai_res.get("success"):
            return {"success": False, "error": ai_res.get("error", "Failed to extract tasks with local AI.")}

        raw_response = ai_res.get("response", "")
        parsed_data = self.ollama.extract_json_from_text(raw_response)

        # Fallback if JSON format failed or was slightly malformed
        if not parsed_data or not isinstance(parsed_data, dict):
            # Try to build a structured fallback response from text
            return {
                "success": True,
                "summary": "Extracted action items from text.",
                "tasks": [
                    {
                        "id": 1,
                        "task": raw_response[:200],
                        "deadline": "Review needed",
                        "priority": "Medium",
                        "assignee": "Unassigned",
                        "category": "General",
                    }
                ],
                "raw_text": raw_response,
                "model_used": ai_res.get("model", ""),
            }

        # Normalize parsed tasks
        tasks: List[Dict[str, Any]] = parsed_data.get("tasks", [])
        normalized_tasks = []
        for i, t in enumerate(tasks, start=1):
            normalized_tasks.append({
                "id": t.get("id", i),
                "task": str(t.get("task", "Untitled task")),
                "deadline": str(t.get("deadline", "Not specified")),
                "priority": str(t.get("priority", "Medium")).capitalize(),
                "assignee": str(t.get("assignee", "Unassigned")),
                "category": str(t.get("category", "General")),
                "completed": False,
            })

        return {
            "success": True,
            "summary": parsed_data.get("summary", "Tasks extracted successfully."),
            "tasks": normalized_tasks,
            "total_tasks": len(normalized_tasks),
            "model_used": ai_res.get("model", ""),
        }


# Global singleton
task_extractor = TaskExtractor()
