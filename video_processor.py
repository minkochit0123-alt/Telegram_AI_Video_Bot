import os


def check_video_file(path):
    if not path:
        return False

    if not os.path.isfile(path):
        return False

    return path.lower().endswith((".mp4", ".mov", ".webm"))


def check_image_file(path):
    if not path:
        return False

    if not os.path.isfile(path):
        return False

    return path.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))


def get_video_status():
    return {
        "success": False,
        "status": "waiting_for_cloud_api",
        "message": "Video processing engine is not connected yet."
    }


def get_file_size_mb(path):
    if not os.path.isfile(path):
        return 0

    return round(os.path.getsize(path) / (1024 * 1024), 2)
def check_video_size(path, max_size_mb=50):
    if not check_video_file(path):
        return False

    return get_file_size_mb(path) <= max_size_mb
def check_image_size(path, max_size_mb=20):
    if not check_image_file(path):
        return False

    return get_file_size_mb(path) <= max_size_mb


def get_local_test_status():
    return {
        "success": True,
        "status": "local_test_ready",
        "message": "Local test mode is ready. No cloud API or credits used."
    }
