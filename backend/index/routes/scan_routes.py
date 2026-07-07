import os, threading
from flask import Blueprint, jsonify, request
from config import BASE_DIR
from backend.index.services.scan_service import scan_folders, scan_progress

scan_bp = Blueprint("scan", __name__)
# ✅ trạng thái scan
scan_progress = {
    "status": "idle",
    "current": 0,
    "total": 0
}

@scan_bp.route("/scan", methods=["POST"])
def scan():
    if scan_progress["status"] == "scanning":
        return jsonify({"message": "already scanning"})

    data = request.get_json(silent=True) or {}
    skip_existing = data.get("skip_existing", True)
    selected_path = data.get("path", "")
    scan_root = os.path.join(BASE_DIR, selected_path)

    thread = threading.Thread(target=scan_folders, args=(scan_root, skip_existing))
    thread.start()

    return jsonify({"message": "scan started"})

@scan_bp.route("/scan_status")
def scan_status():
    return jsonify(scan_progress)

def scan_folders(scan_root, skip_existing=True):
    global scan_progress

    scan_progress["status"] = "scanning"
    scan_progress["current"] = 0

    manga_list = []

    print(f"✅ Scan root: {scan_root}")

    # ✅ 1. chỉ scan trong folder được chọn
    for root, dirs, files in os.walk(scan_root):

        # ✅ bỏ folder thumbnail
        if root.startswith(THUMB_DIR):
            continue

        if is_manga_folder(root):
            manga_list.append(root)

    scan_progress["total"] = len(manga_list)

    # ✅ 2. tạo thumbnail
    for i, folder_path in enumerate(manga_list):

        print(f"[{i+1}/{scan_progress['total']}] {folder_path}")

        thumb_file = get_thumbnail(folder_path)

        if not thumb_file:
            scan_progress["current"] = i + 1
            continue

        # ✅ rel path từ BASE_DIR (rất quan trọng)
        rel_path = os.path.relpath(folder_path, BASE_DIR)

        # ✅ lưu dạng: ._thumbs/AzurLane/abc.jpg
        thumb_path = os.path.join(THUMB_DIR, rel_path + ".jpg")

        # ✅ skip nếu đã có
        if skip_existing and os.path.exists(thumb_path):
            scan_progress["current"] = i + 1
            continue

        os.makedirs(os.path.dirname(thumb_path), exist_ok=True)

        from shutil import copyfile
        copyfile(thumb_file, thumb_path)

        scan_progress["current"] = i + 1

    scan_progress["status"] = "done"

    print("✅ Scan done!")

