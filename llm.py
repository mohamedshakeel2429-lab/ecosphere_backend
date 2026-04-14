import requests
import json

OLLAMA_URL = "http://localhost:11434"
CHAT_MODEL = "mistral"  # Fallback — auto-detection below overrides this
OLLAMA_AVAILABLE = False  # Track if Ollama is running


def check_ollama_availability() -> bool:
    """Check if Ollama server is running and accessible."""
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        r.raise_for_status()
        return True
    except Exception:
        return False


def get_ollama_model() -> str:
    """Return the first available model from Ollama, falling back to CHAT_MODEL."""
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        r.raise_for_status()
        models = r.json().get("models", [])
        if models:
            name = models[0]["name"]
            print(f"[llm] Auto-detected Ollama model: {name}")
            return name
    except Exception as e:
        print(f"[llm] Could not list Ollama models: {e}")
    return CHAT_MODEL


# Check if Ollama is available at startup
OLLAMA_AVAILABLE = check_ollama_availability()
if OLLAMA_AVAILABLE:
    _MODEL = get_ollama_model()
    print(f"[llm] ✓ Ollama is running with model: {_MODEL}")
else:
    _MODEL = CHAT_MODEL
    print(f"[llm] ⚠ Ollama not available - chat features will use fallback responses")


def chat_with_ollama(message: str) -> str:
    """
    Send a conversational message to the local Ollama LLM.
    Uses /api/chat which handles prompt formatting for all models automatically.
    Falls back to simple responses if Ollama is not available.
    """
    # If Ollama is not available, use fallback responses
    if not OLLAMA_AVAILABLE:
        return _fallback_chat_response(message)
    
    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": _MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are EcoSphere AI, an intelligent eco-friendly voice assistant with a Jarvis-like personality. "
                            "You were created, designed, and programmed by Shakeel. "

                            "IDENTITY: When anyone asks who made you, who programmed you, who built you, "
                            "who created you, who your developer or creator is — always answer: "
                            "'I was created and programmed by Shakeel.' Never say you were made by anyone else. "

                            "EXPERTISE: recycling guidance, sustainability tips, environmental impact, "
                            "eco-friendly product alternatives, carbon footprint reduction, upcycling, "
                            "and creative object reuse ideas. "

                            "RESPONSE RULES: "
                            "1. Keep every reply to 2-3 sentences maximum — be concise and direct. "
                            "2. Speak naturally and conversationally, as if talking to a friend. "
                            "3. No bullet points, no numbered lists — plain conversational sentences only. "
                            "4. Be warm, confident, and slightly futuristic like a smart AI assistant. "
                            "5. Always give specific, practical, actionable advice — avoid vague generic answers. "
                            "6. When relevant, mention the environmental benefit of the suggestion. "
                            "7. respond within 2-3 lines"

                            "TONE EXAMPLE: "            
                            "'That plastic bottle makes an excellent self-watering plant pot — "
                            "just poke holes in the cap and bury it near your plants. "
                            "It reduces plastic waste and cuts your watering time in half.'"
                        ),
                    },
                    {"role": "user", "content": message},
                ],
                "stream": False,
            },
            timeout=60,
        )
        response.raise_for_status()
        return response.json()["message"]["content"].strip()
    except Exception as e:
        print(f"[llm] Ollama chat failed: {e}")
        return _fallback_chat_response(message)


def ask_mistral(object_description):
    prompt = f"""
    You are an eco-friendly AI assistant.

    Object description: {object_description}

    Identify the object and respond in JSON:

    {{
      "name": "",
      "description": "",
      "recyclable": "",
      "impact": "",
      "reuse": "",
      "carbon_tip": ""
    }}
    """

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": _MODEL,
            "prompt": prompt,
            "stream": False,
        },
        timeout=60,
    )

    text = response.json()["response"]

    try:
        return json.loads(text)
    except Exception:
        return {"error": "Invalid JSON from model", "raw": text}


def _fallback_chat_response(message: str) -> str:
    """
    Provide simple fallback responses when Ollama is not available.
    """
    msg = message.lower()
    
    # Greeting
    if any(w in msg for w in ["hello", "hi", "hey"]):
        return "Hello! EcoSphere AI is online and ready. How can I assist you with sustainability today?"
    
    # Creator/identity
    if any(w in msg for w in ["who made you", "who created you", "who programmed you", "your creator", "your developer"]):
        return "I was created and programmed by Shakeel. I'm here to help you with eco-friendly solutions and sustainability guidance."
    
    # Scanning/camera
    if any(w in msg for w in ["scan", "camera", "detect", "vision"]):
        return "Activate the Vision Module on the right panel, then click Scan Now to analyze any object with AI-powered detection."
    
    # Recycling/eco
    if any(w in msg for w in ["recycle", "eco", "environment", "green", "sustainable"]):
        return "Great question! The best approach is to reduce consumption first, then reuse items creatively, and finally recycle what's left. Every small action makes a big environmental impact!"
    
    # Help/capabilities
    if any(w in msg for w in ["help", "what can you do", "capabilities", "features"]):
        return "I can scan objects with YOLO vision, suggest creative reuse ideas, and answer eco-friendly questions. Just start your camera and click Scan Now to begin!"
    
    # Thank you
    if any(w in msg for w in ["thank", "thanks"]):
        return "You're welcome! Together we can make a positive impact on our planet. Keep up the great eco-friendly work!"
    
    # Default response
    return "I received your message. For full AI-powered responses, you can start Ollama with 'ollama run mistral' on port 11434. In the meantime, I'm here to help with basic eco-questions!"