import requests

API_URL = "https://api-inference.huggingface.co/models/Salesforce/blip-image-captioning-base"

headers = {
    "Authorization": "Bearer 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",
    "Content-Type": "application/octet-stream"
}

def detect_object(image_path):
    with open(image_path, "rb") as f:
        data = f.read()

    response = requests.post(API_URL, headers=headers, data=data)

    print("STATUS:", response.status_code)

    # 🔥 IMPORTANT: check if HTML returned
    if "text/html" in response.headers.get("content-type", ""):
        return "HuggingFace API error (HTML response)"

    try:
        result = response.json()
    except:
        return "Invalid JSON from HuggingFace"

    # handle errors
    if isinstance(result, dict) and "error" in result:
        return f"HF Error: {result['error']}"

    if isinstance(result, list):
        return result[0].get("generated_text", "Unknown")

    return "Unknown object"