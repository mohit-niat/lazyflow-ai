"""
LazyFlow AI - 1-Click Startup Script
Verifies Ollama & Gemma 3 availability and launches the FastAPI web app.
"""
import sys
import time
import webbrowser
import uvicorn
import requests

OLLAMA_URL = "http://127.0.0.1:11434"
APP_HOST = "127.0.0.1"
APP_PORT = 8000


def print_banner():
    print("""
============================================================
       🌊  L A Z Y F L O W   A I   (v1.0.0)
       Local AI Productivity & Safe File Management
============================================================
    """)


def check_ollama():
    print("🔍 [1/3] Checking Ollama local server...")
    try:
        res = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        if res.status_code == 200:
            models = [m.get("name") for m in res.json().get("models", [])]
            print(f"   ✓ Ollama is running ({len(models)} models found)")
            gemma_models = [m for m in models if "gemma3" in m]
            if gemma_models:
                print(f"   ✓ Local Gemma 3 detected: {', '.join(gemma_models)}")
            else:
                print("   ⚠️ Notice: Gemma 3 not found in Ollama models list.")
                print("      Run: `ollama run gemma3:1b` in another terminal to download it.")
            return True
        else:
            print(f"   ⚠️ Ollama responded with HTTP {res.status_code}")
            return False
    except Exception:
        print("   ❌ Ollama server is not running or not responding at http://127.0.0.1:11434.")
        print("      To start Ollama, open a terminal and run:")
        print("         ollama serve")
        print("      (LazyFlow AI will still run, but AI features will wait for Ollama)\n")
        return False


def main():
    print_banner()
    ollama_ok = check_ollama()

    print(f"🚀 [2/3] Preparing LazyFlow AI web server on http://{APP_HOST}:{APP_PORT}...")
    print("🔒 [3/3] Safety Guardrails: Active (Deletion Disabled, Confirmations Required)")
    print("\nStarting server... Press Ctrl+C to stop.")

    # Automatically open browser after 1.5 seconds in background
    def open_browser():
        time.sleep(1.5)
        webbrowser.open(f"http://{APP_HOST}:{APP_PORT}")

    import threading
    threading.Thread(target=open_browser, daemon=True).start()

    # Start FastAPI / Uvicorn server
    uvicorn.run(
        "backend.app:app",
        host=APP_HOST,
        port=APP_PORT,
        log_level="info",
        reload=False,
    )


if __name__ == "__main__":
    main()
