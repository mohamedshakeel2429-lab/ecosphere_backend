import urllib.parse


def generate_idea_images(ideas: list[str], object_label: str) -> dict:
    """
    Build Pollinations.ai image URLs for each reuse idea.
    No API key required — images are generated on demand when the browser loads the URL.

    Key fixes vs original:
    - quote(prompt, safe='') encodes ALL special chars including '/' so the URL path is valid
    - Removed the invalid 'enhance=true' parameter that was causing generation failures
    - Shorter, focused prompts for faster and more reliable generation
    """
    images = []
    for i, idea in enumerate(ideas[:3]):
        # Keep prompt short — long prompts slow generation and can cause failures
        short_idea = idea[:60].rstrip(',.')
        prompt = (
            f"eco-friendly DIY reuse of {object_label}: {short_idea}, "
            "product photography, white background, soft studio lighting, photorealistic"
        )
        # safe='' ensures '/' and other path-breaking chars are encoded
        encoded = urllib.parse.quote(prompt, safe='')
        url = (
            f"https://image.pollinations.ai/prompt/{encoded}"
            f"?width=512&height=512&nologo=true&seed={i + 100}"
        )
        images.append(url)

    return {"images": images}
