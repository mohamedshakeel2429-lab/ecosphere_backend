import os
import json

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Fallback ideas for common YOLO-detected objects
_FALLBACK = {
    "bottle": [
        "Turn into a self-watering plant pot by cutting the bottom half",
        "Build a drip-irrigation system by piercing small holes in the cap",
        "Convert into a hanging bird feeder with string and seed holes",
    ],
    "cup": [
        "Use as a desktop organiser for pens, scissors, and cables",
        "Repurpose as a seed-starter planter filled with potting mix",
        "Create a mini herb garden on your windowsill",
    ],
    "book": [
        "Donate to a local library, school, or Little Free Library",
        "Hollow it out to make a decorative secret-storage box",
        "Fold pages into origami art or use as eco-friendly gift wrap",
    ],
    "cell phone": [
        "Repurpose as a dedicated smart-home controller or music player",
        "Install a security-camera app and mount it as a home monitor",
        "Donate through a certified e-waste program to recover rare metals",
    ],
    "laptop": [
        "Install a lightweight Linux distro and use as a home media server",
        "Donate to a school, NGO, or refurbishment charity",
        "Repurpose as a always-on digital photo frame or dashboard display",
    ],
    "keyboard": [
        "Harvest individual keycaps for art, labelling, or cosplay props",
        "Donate to a maker-space or school electronics workshop",
        "Disassemble as a hands-on electronics learning kit for kids",
    ],
    "chair": [
        "Sand, repaint, and reupholster for a completely fresh look",
        "Donate to a local charity shop, shelter, or community centre",
        "Repurpose the legs as industrial-style shelf brackets",
    ],
    "tv": [
        "Convert into a retro-style fish tank or terrarium display",
        "Donate working units to a community centre or shelter",
        "Recycle at a certified e-waste facility to recover glass and metals",
    ],
    "mouse": [
        "Donate working units to a school or community computer lab",
        "Disassemble for the optical sensor — useful in DIY robotics projects",
        "Recycle at a local e-waste drop-off point",
    ],
    "person": [
        "Share eco-friendly habits with three people in your network today",
        "Start a neighbourhood recycling or zero-waste challenge",
        "Volunteer an hour a week at a local sustainability initiative",
    ],
}


def analyze_with_gemini(image_path: str, detected_label: str) -> dict:
    """
    Send image + label to Gemini Vision and get 3 reuse/recycle ideas.
    Falls back gracefully if the API key is missing or the call fails.
    """
    if GEMINI_API_KEY:
        try:
            result = _call_gemini(image_path, detected_label)
            if result:
                return result
        except Exception as e:
            print(f"[gemini_vision] API call failed, using fallback: {e}")

    return _fallback_ideas(detected_label)


def _call_gemini(image_path: str, detected_label: str) -> dict | None:
    import google.generativeai as genai
    from PIL import Image

    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-1.5-flash")

    img = Image.open(image_path)

    prompt = (
        f"Analyze this object: {detected_label}. "
        "Suggest exactly 3 creative and practical reuse or recycling ideas. "
        "Each idea must be one short, actionable sentence (max 12 words). "
        "Respond ONLY with valid JSON in this exact format, no markdown:\n"
        '{"object": "' + detected_label + '", "ideas": ["idea1", "idea2", "idea3"]}'
    )

    response = model.generate_content([prompt, img])
    text = response.text.strip()

    # Strip markdown fences if present
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()

    data = json.loads(text)

    # Validate structure
    if isinstance(data.get("ideas"), list) and len(data["ideas"]) >= 1:
        return {"object": data["object"], "ideas": data["ideas"][:3]}

    return None


def chat_with_gemini(user_message: str) -> str:
    """
    Send a conversational message to Gemini and get a response.
    Falls back to a simple reply if the API key is missing or call fails.
    """
    if GEMINI_API_KEY:
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-1.5-flash")
            system_ctx = (
                "You are EcoSphere AI, an intelligent eco-friendly holographic assistant. "
                "You help users with environmental awareness, recycling, sustainability, "
                "and general knowledge. Keep replies concise — 2 to 3 sentences max. "
                "Speak in a friendly, confident, slightly futuristic tone."
            )
            response = model.generate_content(f"{system_ctx}\n\nUser: {user_message}")
            return response.text.strip()
        except Exception as e:
            print(f"[gemini_chat] API call failed: {e}")

    # Fallback responses
    msg = user_message.lower()
    if any(w in msg for w in ["hello", "hi", "hey"]):
        return "Hello! EcoSphere AI is online and ready. How can I assist you today?"
    if "scan" in msg or "camera" in msg:
        return "Activate the Vision Module on the right panel, then click Scan Now to analyse any object."
    if any(w in msg for w in ["recycle", "eco", "environment", "green"]):
        return "Great question! Reducing consumption is the highest-impact action. After that, reuse, then recycle."
    if any(w in msg for w in ["help", "what can you do", "capabilities"]):
        return "I can scan objects with YOLO vision, suggest reuse ideas with Gemini AI, and answer eco-friendly questions. Just ask!"
    return "I received your message. For full AI responses, make sure the Gemini API key is configured in the backend."


def _fallback_ideas(label: str) -> dict:
    label_lower = label.lower()
    for key, ideas in _FALLBACK.items():
        if key in label_lower or label_lower in key:
            return {"object": label, "ideas": ideas}

    return {
        "object": label,
        "ideas": [
            f"Repair and continue using the {label} to extend its life",
            f"Donate the {label} to a local charity or community group",
            f"Check your local recycling centre for {label} drop-off options",
        ],
    }
