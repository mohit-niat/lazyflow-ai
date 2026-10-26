"""
LazyFlow AI - Ollama Client
Lightweight, resilient interface to local Gemma 3 models running via Ollama.
100% offline and private.
"""
import json
import re
from typing import Any, Dict, List, Optional
import requests

from .config import OLLAMA_BASE_URL, DEFAULT_MODEL, REQUEST_TIMEOUT_SECONDS


class OllamaClient:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, default_model: str = DEFAULT_MODEL):
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model

    def is_available(self) -> bool:
        """Check if Ollama server is running and responding."""
        try:
            res = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return res.status_code == 200
        except Exception:
            return False

    def list_models(self) -> List[Dict[str, Any]]:
        """List all models currently installed in Ollama."""
        try:
            res = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if res.status_code == 200:
                data = res.json()
                return [
                    {
                        "name": m.get("name"),
                        "size": m.get("size", 0),
                        "modified_at": m.get("modified_at", ""),
                    }
                    for m in data.get("models", [])
                ]
            return []
        except Exception as e:
            return []

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.2,
        format_json: bool = False,
    ) -> Dict[str, Any]:
        """
        Send a prompt to Gemma 3 through Ollama and return the text response.
        """
        selected_model = model or self.default_model
        payload: Dict[str, Any] = {
            "model": selected_model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }
        if system:
            payload["system"] = system
        if format_json:
            payload["format"] = "json"

        try:
            res = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
            if res.status_code == 200:
                result = res.json()
                return {
                    "success": True,
                    "response": result.get("response", "").strip(),
                    "model": selected_model,
                    "total_duration": result.get("total_duration", 0),
                }
            return {
                "success": False,
                "error": f"Ollama error (HTTP {res.status_code}): {res.text}",
                "model": selected_model,
            }
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "Could not connect to Ollama. Make sure Ollama is running.",
                "model": selected_model,
            }
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": f"Ollama request timed out after {REQUEST_TIMEOUT_SECONDS}s. Try using 'gemma3:1b' for faster inference.",
                "model": selected_model,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "model": selected_model,
            }

    def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
    ) -> Dict[str, Any]:
        """
        Multi-turn chat completion using Ollama's chat API.
        """
        selected_model = model or self.default_model
        payload = {
            "model": selected_model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }
        try:
            res = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
            if res.status_code == 200:
                result = res.json()
                message = result.get("message", {})
                return {
                    "success": True,
                    "role": message.get("role", "assistant"),
                    "content": message.get("content", "").strip(),
                    "model": selected_model,
                }
            return {
                "success": False,
                "error": f"Ollama chat error (HTTP {res.status_code}): {res.text}",
                "model": selected_model,
            }
        except Exception as e:
            return {"success": False, "error": str(e), "model": selected_model}

    def extract_json_from_text(self, text: str) -> Optional[Any]:
        """
        Robustly extracts JSON data from LLM responses even if wrapped in markdown code blocks.
        """
        if not text:
            return None
        # Try direct parse
        text_clean = text.strip()
        try:
            return json.loads(text_clean)
        except Exception:
            pass

        # Try to match ```json ... ``` or ``` ... ```
        block_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text_clean, re.IGNORECASE)
        if block_match:
            try:
                return json.loads(block_match.group(1).strip())
            except Exception:
                pass

        # Try finding outermost { ... } or [ ... ]
        curly_match = re.search(r"(\{[\s\S]*\})", text_clean)
        if curly_match:
            try:
                return json.loads(curly_match.group(1))
            except Exception:
                pass

        bracket_match = re.search(r"(\[[\s\S]*\])", text_clean)
        if bracket_match:
            try:
                return json.loads(bracket_match.group(1))
            except Exception:
                pass

        return None


# Global singleton instance
ollama = OllamaClient()
