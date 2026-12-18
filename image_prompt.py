import os
import time
import threading
from gradio_client import Client, handle_file

SPACE_ID = "MnjMariia/blip-image-captioning-demo"

_client = None
_client_lock = threading.Lock()


def get_client():
    global _client

    if _client is None:
        with _client_lock:
            if _client is None:
                print("[BLIP] Connecting to Space...", flush=True)
                started = time.perf_counter()
                _client = Client(SPACE_ID)
                print(
                    f"[BLIP] Connected in {time.perf_counter() - started:.1f}s",
                    flush=True
                )

    return _client


def generate_image_prompt(image_path):
    if not image_path or not os.path.isfile(image_path):
        return {
            "success": False,
            "error": "Image file not found."
        }

    try:
        client = get_client()

        started = time.perf_counter()
        print("[BLIP] Image analysis started...", flush=True)

        caption = client.predict(
            image=handle_file(image_path),
            api_name="/caption_image"
        )

        print(
            f"[BLIP] Image analysis finished in "
            f"{time.perf_counter() - started:.1f}s",
            flush=True
        )

        caption = str(caption).strip()

        if not caption:
            return {
                "success": False,
                "error": "BLIP returned an empty caption."
            }

        prompt = f"""
Create a realistic cinematic image-to-video animation.

Image description:
{caption}

Instructions:
- Preserve the original subject and appearance.
- Keep original clothing, colors and environment.
- Add subtle, natural movements.
- Use gentle environmental motion.
- Use smooth cinematic camera movement.
- Preserve the original composition.
- Avoid unnecessary scene changes.
- Avoid distorted faces and unnatural motion.
- Maintain realistic visual details.

Output: High-quality cinematic video with natural motion.
"""

        return {
            "success": True,
            "caption": caption,
            "prompt": prompt.strip()
        }

    except Exception as e:
        print(f"[BLIP] ERROR: {str(e)[:300]}", flush=True)
        return {
            "success": False,
            "error": str(e)[:500]
        }
