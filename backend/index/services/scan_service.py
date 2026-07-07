import os
from shutil import copyfile
from config import THUMB_DIR, BASE_DIR
from backend.index.services.manga_service import is_manga_folder
from backend.index.services.thumbnail_service import get_thumbnail

# ✅ trạng thái scan toàn cục
scan_progress = {
    "status": "idle",
    "current": 0,
    "total": 0
}

def scan_folders(scan_root, skip_existing=True):
    """
    Quét thư mục manga, tạo thumbnail và cập nhật trạng thái scan.
    """
    global scan_progress
    scan_progress.update({"status": "scanning", "current": 0})

    manga_list = []

    print(f"✅ Scan root: {scan_root}")

    # ✅ 1. duyệt toàn bộ thư mục con
    for root, dirs, files in os.walk(scan_root):
        # bỏ qua thư mục thumbnail
        if root.startswith(THUMB_DIR):
            continue
        if is_manga_folder(root):
            manga_list.append(root)

    scan_progress["total"] = len(manga_list)

    # ✅ 2. tạo thumbnail cho từng manga
    for i, folder_path in enumerate(manga_list):
        print(f"[{i+1}/{scan_progress['total']}] {folder_path}")

        thumb_file = get_thumbnail(folder_path)
        if not thumb_file:
            scan_progress["current"] = i + 1
            continue

        # đường dẫn tương đối từ BASE_DIR
        rel_path = os.path.relpath(folder_path, BASE_DIR)
        thumb_path = os.path.join(THUMB_DIR, rel_path + ".jpg")

        # bỏ qua nếu đã có thumbnail
        if skip_existing and os.path.exists(thumb_path):
            scan_progress["current"] = i + 1
            continue

        os.makedirs(os.path.dirname(thumb_path), exist_ok=True)
        copyfile(thumb_file, thumb_path)

        scan_progress["current"] = i + 1

    scan_progress["status"] = "done"
    print("✅ Scan done!")
