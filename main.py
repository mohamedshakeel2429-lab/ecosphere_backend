import os
import shutil

from dotenv import load_dotenv
load_dotenv()  # loads .env from the backend directory

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from yolo_detector import detect_object
from llm_simple import ask_mistral
from llm import chat_with_ollama
from gemini_vision import analyze_with_gemini, GEMINI_API_KEY
from image_gen import generate_idea_images

app = FastAPI(title="EcoSphere AI Backend", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Health ────────────────────────────────────────────────────────────────────

@app.get("/health")
async def health_check():
    import requests as _req
    gemini_status = "ready" if GEMINI_API_KEY else "fallback"

    # Actually test whether Ollama is reachable instead of always reporting "ready"
    try:
        r = _req.get("http://localhost:11434/api/tags", timeout=2)
        ollama_status = "ready" if r.ok else "offline"
    except Exception:
        ollama_status = "offline"

    return {
        "status": "healthy",
        "modules": {
            "yolo":    "ready",
            "mistral": ollama_status,
            "gemini":  gemini_status,
            "backend": "running",
        },
    }


@app.get("/")
async def root():
    return {"message": "EcoSphere AI Backend", "version": "2.0.0", "docs": "/docs"}


# ── Existing YOLO endpoint ────────────────────────────────────────────────────

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    file_path = None
    try:
        file_path = f"temp_{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        print(f"[/analyze] Detecting object in: {file_path}")
        detected_object = detect_object(file_path)
        print(f"[/analyze] Detected: {detected_object}")

        if not detected_object:
            return {"error": "No object detected. Try again with a clear image."}

        ai_data = ask_mistral(detected_object)
        return {"detected_object": detected_object, "ai_data": ai_data}

    except Exception as e:
        print(f"[/analyze] Error: {e}")
        return {"error": f"Analysis failed: {str(e)}"}
    finally:
        if file_path:
            try:
                os.remove(file_path)
            except Exception:
                pass


# ── Gemini Vision endpoint ────────────────────────────────────────────────────

@app.post("/analyze-object")
async def analyze_object_endpoint(
    file: UploadFile = File(...),
    detected_label: str = Form(...),
):
    """
    Send captured frame + YOLO label to Gemini Vision.
    Returns 3 creative reuse/recycle ideas for the detected object.
    Falls back to curated suggestions if Gemini API key is not set.
    """
    file_path = None
    try:
        file_path = f"temp_gemini_{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        print(f"[/analyze-object] Running Gemini Vision for: {detected_label}")
        result = analyze_with_gemini(file_path, detected_label)
        print(f"[/analyze-object] Ideas: {result['ideas']}")
        return result

    except Exception as e:
        print(f"[/analyze-object] Error: {e}")
        # Soft fallback so the frontend always gets usable ideas
        return {
            "object": detected_label,
            "ideas": [
                f"Repair and continue using the {detected_label}",
                f"Donate the {detected_label} to a local charity or school",
                f"Find a certified recycling point for the {detected_label}",
            ],
        }
    finally:
        if file_path:
            try:
                os.remove(file_path)
            except Exception:
                pass


# ── Voice chat endpoint ───────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat_endpoint(body: ChatRequest):
    """
    General conversational AI endpoint — powered by local Ollama LLM.
    Called by the frontend when the user speaks via voice or types a query.
    """
    try:
        response_text = chat_with_ollama(body.message)
        return {"response": response_text}
    except Exception as e:
        print(f"[/chat] Ollama error: {e}")
        # Friendly error so the user knows what to fix
        if "Connection refused" in str(e) or "Failed to establish" in str(e):
            return {"response": "Ollama is not running. Start it with: ollama serve — then make sure your model is pulled."}
        return {"response": f"Local LLM error: {str(e)}"}


# ── Image generation endpoint ─────────────────────────────────────────────────

class IdeaImagesRequest(BaseModel):
    ideas: list[str]
    object_label: str


@app.post("/generate-idea-images")
async def generate_images(body: IdeaImagesRequest):
    """
    Return Pollinations.ai image URLs for each reuse idea.
    No API key required — generation is triggered when the browser loads the URL.
    """
    try:
        result = generate_idea_images(body.ideas, body.object_label)
        return result
    except Exception as e:
        print(f"[/generate-idea-images] Error: {e}")
        return {"images": []}
