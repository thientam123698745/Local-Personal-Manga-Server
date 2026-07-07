import os
from flask import Blueprint, render_template, jsonify, request, send_from_directory
import threading
import time
from config import THUMB_DIR, BASE_DIR
index_bp = Blueprint('index', __name__)

# ✅ trạng thái scan
scan_progress = {
    "status": "idle",
    "current": 0,
    "total": 0
}
TREE_CACHE = None

def is_manga_folder(path):
    IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp")

    try:
        files = os.listdir(path)
    except:
        return False

    # ✅ bỏ file/folder bắt đầu bằng ._
    files = [f for f in files if not f.startswith("._")]

    # ✅ có ảnh trực tiếp
    if any(f.lower().endswith(IMAGE_EXT) for f in files):
        return True

    # ✅ có folder chap
    for f in files:
        full = os.path.join(path, f)
        if os.path.isdir(full):
            if f.isdigit() or (f.startswith("(") and f.endswith(")") and f[1:-1].isdigit()):
                return True

    return False

def has_manga_in_subtree(path):
    try:
        names = os.listdir(path)
    except:
        return False

    for name in names:
        if name.startswith("._"):
            continue

        full = os.path.join(path, name)

        if not os.path.isdir(full):
            continue

        # ✅ có manga trực tiếp
        if is_manga_folder(full):
            return True

        # ✅ hoặc sâu hơn nữa
        if has_manga_in_subtree(full):
            return True

    return False
def build_tree(base_path):
    tree = []

    try:
        names = sorted(os.listdir(base_path))
    except:
        return tree

    for name in names:

        # ✅ bỏ ._
        if name.startswith("._"):
            continue

        full = os.path.join(base_path, name)

        if not os.path.isdir(full):
            continue

        # ❌ bỏ folder manga
        if is_manga_folder(full):
            continue

        # ✅ chỉ giữ folder có manga bên dưới
        if not has_manga_in_subtree(full):
            continue

        children = build_tree(full)

        tree.append({
            "name": name,
            "path": os.path.relpath(full, BASE_DIR),
            "children": children
        })

    return tree

def get_manga_in_folder(relative_path):
    path = os.path.join(BASE_DIR, relative_path)

    mangas = []

    if not os.path.exists(path):
        return mangas

    for name in os.listdir(path):
        full = os.path.join(path, name)

        if os.path.isdir(full) and is_manga_folder(full):
            mangas.append({
                "name": name,
                "path": os.path.join(relative_path, name)
            })

    return mangas

# ✅ lấy thumbnail theo logic bạn yêu cầu
def get_thumbnail(folder_path):
    IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp")

    # ✅ 1. ảnh trực tiếp trong folder
    for f in sorted(os.listdir(folder_path)):
        if f.lower().endswith(IMAGE_EXT):
            return os.path.join(folder_path, f)

    # ✅ 2. lấy chap (1), 1, 2...
    chap_list = []

    for name in os.listdir(folder_path):
        full = os.path.join(folder_path, name)

        if os.path.isdir(full):
            num = None

            if name.isdigit():
                num = int(name)
            elif name.startswith("(") and name.endswith(")") and name[1:-1].isdigit():
                num = int(name[1:-1])

            if num is not None:
                chap_list.append((num, full))

    chap_list.sort(key=lambda x: x[0])

    # ✅ 3. lấy ảnh từ chap đầu tiên
    for _, chap_path in chap_list:
        for f in sorted(os.listdir(chap_path)):
            if f.lower().endswith(IMAGE_EXT):
                return os.path.join(chap_path, f)

    return None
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


@index_bp.route("/scan", methods=["POST"])
def scan():
    if scan_progress["status"] == "scanning":
        return jsonify({"message": "already scanning"})

    data = request.get_json(silent=True) or {}

    skip_existing = data.get("skip_existing", True)

    # ✅ nhận path từ frontend
    selected_path = data.get("path", "")
    scan_root = os.path.join(BASE_DIR, selected_path)

    print(f"Scan root: {scan_root}")  # ✅ debug

    thread = threading.Thread(
        target=scan_folders,
        args=(scan_root, skip_existing)
    )
    thread.start()

    return jsonify({"message": "scan started"})


# ✅ API status
@index_bp.route("/scan_status")
def scan_status():
    return jsonify(scan_progress)

@index_bp.route("/thumb/<path:filename>")
def serve_thumb(filename):
    return send_from_directory(THUMB_DIR, filename)

@index_bp.route("/image/<path:filename>")
def serve_image(filename):
    return send_from_directory(BASE_DIR, filename)

@index_bp.route("/")
def index():
    
    global TREE_CACHE

    if TREE_CACHE is None:
        print("Building tree...")
        TREE_CACHE = build_tree(BASE_DIR)

    selected_path = request.args.get("path", "")

    full_path = os.path.join(BASE_DIR, selected_path)

    mangas = []

    if not os.path.exists(full_path):
        full_path = BASE_DIR

    for folder in os.listdir(full_path):

        if folder == "._thumbs":
            continue

        folder_path = os.path.join(full_path, folder)

        if not os.path.isdir(folder_path):
            continue

        # ✅ check có phải manga không
        if not is_manga_folder(folder_path):
            continue

        # ✅ đường dẫn tương đối manga
        rel_path = os.path.join(selected_path, folder)

        # ✅ đường dẫn file thumb

        rel_path = os.path.join(selected_path, folder)

        # ✅ file thumbnail đúng format mới (.jpg cùng tên folder)
        thumb_path = os.path.join(THUMB_DIR, rel_path + ".jpg")

        if os.path.exists(thumb_path):
            thumb = f"/thumb/{(rel_path + '.jpg').replace('\\', '/')}"
        else:
            thumb = None   # ❗ không fallback image nữa (để tránh load chậm)

        mangas.append({
            "name": folder,
            "thumb": thumb,
            "path": os.path.join(selected_path, folder)
        })

    # ✅ sidebar tree
    tree = TREE_CACHE

    return render_template(
        "index.html",
        mangas=mangas,
        tree=tree,
        selected=selected_path
    )