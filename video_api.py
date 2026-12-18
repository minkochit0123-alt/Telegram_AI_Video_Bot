import os
import threading
import time
import shutil
import requests
from huggingface_hub import HfFolder
from gradio_client import Client, handle_file

SPACE_ID = "zerogpu-aoti/wan2-2-fp8da-aoti-faster"
OUTPUT_DIR = "outputs"

_wan_client = None
_wan_lock = threading.Lock()

def get_wan_client():
    global _wan_client
    if _wan_client is None:
        with _wan_lock:
            if _wan_client is None:
                print("[WAN] Connecting to Space...", flush=True)
                _wan_client = Client(SPACE_ID)
                print("[WAN] Client ready.", flush=True)
    return _wan_client

def get_zero_gpu_quota():
    token = HfFolder.get_token()

    if not token:
        return {"success": False, "error": "Hugging Face login required."}

    try:
        response = requests.get(
            "https://huggingface.co/api/spaces/zero-gpu/quota",
            headers={"Authorization": f"Bearer {token}"},
            timeout=20
        )
        response.raise_for_status()
        data = response.json()

        return {
            "success": True,
            "remaining": data.get("current"),
            "total": data.get("base"),
            "runs_remaining": data.get("runs", {}).get("remaining"),
            "resets_at": data.get("resetsAt")
        }
    except Exception as e:
        return {"success": False, "error": str(e)[:200]}


def generate_video(image_path, prompt):
    if not image_path or not os.path.isfile(image_path):
        return {"success": False, "error": "Input image not found."}

    if not prompt or not prompt.strip():
        return {"success": False, "error": "Prompt is empty."}

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    quota = get_zero_gpu_quota()
    if quota.get("success"):
        remaining = quota.get("remaining")
        runs = quota.get("runs_remaining")

        if remaining is not None and remaining <= 0:
            return {"success": False, "error": "FREE_ZERO_GPU_QUOTA_EXHAUSTED"}

        if runs is not None and runs <= 0:
            return {"success": False, "error": "FREE_ZERO_GPU_RUNS_EXHAUSTED"}

    try:
        started = time.perf_counter()
        print("[WAN] Connecting to Hugging Face Space...", flush=True)

        client = get_wan_client()
        print(
            f"[WAN] Connected in {time.perf_counter() - started:.1f}s",
            flush=True
        )

        predict_started = time.perf_counter()
        print("[WAN] Video generation started. Waiting for result...", flush=True)

        result = client.predict(
            input_image=handle_file(image_path),
            prompt=prompt.strip(),
            steps=6,
            negative_prompt="blurry, distorted, low quality, static image",
            duration_seconds=3.5,
            guidance_scale=1,
            guidance_scale_2=1,
            seed=42,
            randomize_seed=True,
            api_name="/generate_video"
        )

        print(
            f"[WAN] Generation returned in {time.perf_counter() - predict_started:.1f}s",
            flush=True
        )

        generated_path = result[0]

        if not generated_path or not os.path.isfile(generated_path):
            return {
                "success": False,
                "error": "Wan 2.2 did not return a valid video file."
            }

        output_path = os.path.join(
            OUTPUT_DIR,
            f"wan_{os.path.basename(generated_path)}"
        )
        shutil.copy2(generated_path, output_path)

        return {
            "success": True,
            "video_path": output_path,
            "seed": result[1]
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)[:500]
        }


LTX_SPACE_ID = "Lightricks/ltx-video-distilled"


def generate_text_video(prompt):
    if not prompt or not prompt.strip():
        return {"success": False, "error": "Prompt is empty."}

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    quota = get_zero_gpu_quota()
    if quota.get("success"):
        remaining = quota.get("remaining")
        runs = quota.get("runs_remaining")

        if remaining is not None and remaining <= 0:
            return {"success": False, "error": "FREE_ZERO_GPU_QUOTA_EXHAUSTED"}

        if runs is not None and runs <= 0:
            return {"success": False, "error": "FREE_ZERO_GPU_RUNS_EXHAUSTED"}

    try:
        client = Client(LTX_SPACE_ID)

        result = client.predict(
            prompt=prompt.strip(),
            negative_prompt="blurry, distorted, low quality, jittery motion",
            input_image_filepath=None,
            input_video_filepath=None,
            height_ui=1024,
            width_ui=576,
            mode="text-to-video",
            duration_ui=5,
            ui_frames_to_use=9,
            seed_ui=42,
            randomize_seed=True,
            ui_guidance_scale=1,
            improve_texture_flag=True,
            api_name="/text_to_video"
        )

        generated_path = result[0]["video"]

        if not generated_path or not os.path.isfile(generated_path):
            return {
                "success": False,
                "error": "LTX did not return a valid video file."
            }

        output_path = os.path.join(
            OUTPUT_DIR,
            f"ltx_{os.path.basename(generated_path)}"
        )

        shutil.copy2(generated_path, output_path)

        return {
            "success": True,
            "video_path": output_path,
            "seed": result[1]
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)[:500]
        }
