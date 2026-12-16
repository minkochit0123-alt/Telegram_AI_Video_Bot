from gradio_client import Client
from video_api import SPACE_ID, LTX_SPACE_ID
from video_processor import get_local_test_status


def check_space(space_id):
    try:
        client = Client(space_id)
        return {
            "success": True,
            "status": "CONNECTED"
        }
    except Exception as e:
        return {
            "success": False,
            "status": "UNAVAILABLE",
            "error": str(e)[:200]
        }


def run_health_check():
    print("===== MY VIDEO AI HEALTH CHECK =====")

    processor = get_local_test_status()
    wan = check_space(SPACE_ID)
    ltx = check_space(LTX_SPACE_ID)

    print("Video Processor:", processor["status"])
    print("Wan 2.2 Cloud:", wan["status"])
    print("LTX Text-to-Video:", ltx["status"])

    print("ZeroGPU Quota: UNKNOWN (not checked)")
    print("Credits: NOT DEDUCTED")

    if processor["success"] and wan["success"] and ltx["success"]:
        print("Overall Status: CONNECTIONS OK")
    else:
        print("Overall Status: CHECK REQUIRED")

    print("Note: Connected does not guarantee free quota.")


if __name__ == "__main__":
    run_health_check()
