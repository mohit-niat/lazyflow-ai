"""
LazyFlow AI - PDF Summarizer
Extracts text from local PDFs completely offline using pypdf and generates
structured summaries and insights using local Gemma 3 via Ollama.
No file or text leaves your machine.
"""
from pathlib import Path
from typing import Any, Dict, List, Optional
import pypdf

from .ollama_client import ollama


class PDFSummarizer:
    def __init__(self, ollama_client=ollama):
        self.ollama = ollama_client

    def extract_text(self, pdf_path: str, max_pages: int = 50) -> Dict[str, Any]:
        """
        Extract text from a local PDF file.
        Completely local and offline.
        """
        path = Path(pdf_path).resolve()
        if not path.exists():
            return {"success": False, "error": f"PDF file not found: {path}"}
        if path.suffix.lower() != ".pdf":
            return {"success": False, "error": f"File is not a PDF: {path.name}"}

        try:
            reader = pypdf.PdfReader(str(path))
            total_pages = len(reader.pages)

            if reader.is_encrypted:
                try:
                    # Attempt empty password decryption
                    reader.decrypt("")
                except Exception:
                    return {"success": False, "error": "This PDF is password-protected and cannot be read."}

            pages_to_read = min(total_pages, max_pages)
            extracted_pages: List[Dict[str, Any]] = []
            full_text_parts: List[str] = []

            for i in range(pages_to_read):
                page = reader.pages[i]
                text = page.extract_text() or ""
                clean_text = text.strip()
                extracted_pages.append({"page_number": i + 1, "text": clean_text})
                if clean_text:
                    full_text_parts.append(f"--- Page {i + 1} ---\n{clean_text}")

            combined_text = "\n\n".join(full_text_parts)

            if not combined_text.strip():
                return {
                    "success": False,
                    "error": "No selectable text found. This PDF may contain scanned images or bitmaps without text.",
                    "total_pages": total_pages,
                }

            return {
                "success": True,
                "file_name": path.name,
                "file_size": path.stat().st_size,
                "total_pages": total_pages,
                "pages_read": pages_to_read,
                "char_count": len(combined_text),
                "text": combined_text,
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to extract PDF: {str(e)}"}

    def summarize(
        self,
        pdf_path: str,
        model: Optional[str] = None,
        max_context_chars: int = 12000,
    ) -> Dict[str, Any]:
        """
        Extracts PDF text and uses Gemma 3 to generate an executive summary, key takeaways, and action points.
        """
        extract_res = self.extract_text(pdf_path)
        if not extract_res.get("success"):
            return extract_res

        raw_text = extract_res["text"]
        truncated = False
        if len(raw_text) > max_context_chars:
            raw_text = raw_text[:max_context_chars] + "\n\n[... Text truncated for model context ...]"
            truncated = True

        prompt = f"""You are LazyFlow AI, an intelligent executive document analyst.
Analyze the following document text and produce a clean, comprehensive summary with these exact sections:

### 📌 Document Overview
A clear 2-3 sentence description of the document's main purpose and context.

### 🔑 Key Takeaways
- Bullet points covering the most important facts, findings, and arguments.

### 📊 Notable Details & Figures
- Important numbers, dates, monetary amounts, or statistics mentioned.

### ⚡ Action Items & Next Steps
- Concrete actions, responsibilities, or recommendations outlined in the document (or write "None explicitly stated" if none).

Document Text:
\"\"\"
{raw_text}
\"\"\"
"""
        system = "You are a precise, objective document summarizer. Respond with clear, structured Markdown."
        ai_res = self.ollama.generate(
            prompt=prompt,
            system=system,
            model=model,
            temperature=0.2,
        )

        if not ai_res.get("success"):
            return {
                "success": False,
                "error": ai_res.get("error", "Failed to generate summary with local Gemma 3."),
                "file_name": extract_res["file_name"],
                "total_pages": extract_res["total_pages"],
            }

        return {
            "success": True,
            "file_name": extract_res["file_name"],
            "total_pages": extract_res["total_pages"],
            "pages_read": extract_res["pages_read"],
            "truncated": truncated,
            "summary": ai_res.get("response", ""),
            "model_used": ai_res.get("model", ""),
        }

    def ask_question(
        self,
        pdf_path: str,
        question: str,
        model: Optional[str] = None,
        max_context_chars: int = 12000,
    ) -> Dict[str, Any]:
        """
        Answers a user's specific question based on the content of the PDF.
        """
        if not question or not question.strip():
            return {"success": False, "error": "Question cannot be empty."}

        extract_res = self.extract_text(pdf_path)
        if not extract_res.get("success"):
            return extract_res

        raw_text = extract_res["text"]
        if len(raw_text) > max_context_chars:
            raw_text = raw_text[:max_context_chars] + "\n\n[... Remaining pages omitted ...]"

        prompt = f"""You are a helpful document assistant. Answer the user's question strictly using the provided document excerpt.
If the answer cannot be found in the document, politely state that the document does not contain that information.

Document:
\"\"\"
{raw_text}
\"\"\"

Question: {question.strip()}
"""
        ai_res = self.ollama.generate(
            prompt=prompt,
            system="Provide concise, accurate answers citing relevant details from the document.",
            model=model,
            temperature=0.1,
        )

        if not ai_res.get("success"):
            return {"success": False, "error": ai_res.get("error", "Failed to query document.")}

        return {
            "success": True,
            "answer": ai_res.get("response", ""),
            "model_used": ai_res.get("model", ""),
            "file_name": extract_res["file_name"],
        }


# Global singleton
pdf_summarizer = PDFSummarizer()
