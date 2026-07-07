import os
import json
import threading
from flask import Blueprint, jsonify, render_template, request
from config import BASE_DIR, THUMB_DIR, SETTING_DIR
from backend.index.services.tree_service import build_tree
from backend.index.services.manga_service import is_manga_folder

index_bp = Blueprint("index", __name__)
TREE_CACHE = None

TREE_FILE = os.path.join(SETTING_DIR, "tree_cache.json")

def load_tree_cache():
    """Đọc TREE_CACHE từ file nếu có"""
    if os.path.exists(TREE_FILE):
        try:
            with open(TREE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ Lỗi đọc TREE_CACHE: {e}")
    return None

def save_tree_cache(tree):
    """Lưu TREE_CACHE vào file"""
    os.makedirs(SETTING_DIR, exist_ok=True)
    try:
        with open(TREE_FILE, "w", encoding="utf-8") as f:
            json.dump(tree, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"⚠️ Lỗi lưu TREE_CACHE: {e}")

@index_bp.route("/")
def index():
    global TREE_CACHE

    # ✅ nếu chưa có cache thì đọc từ file
    if TREE_CACHE is None:
        TREE_CACHE = load_tree_cache()

    # ✅ nếu file chưa có thì build_tree rồi lưu lại
    if TREE_CACHE is None:
        print("Building tree...")
        TREE_CACHE = build_tree(BASE_DIR)
        save_tree_cache(TREE_CACHE)

    selected_path = request.args.get("path", "")
    full_path = os.path.join(BASE_DIR, selected_path)

    if not os.path.exists(full_path):
        full_path = BASE_DIR

    mangas = []
    try:
        folders = os.listdir(full_path)
    except FileNotFoundError:
        folders = []

    for folder in folders:
        if folder == "._thumbs":
            continue

        folder_path = os.path.join(full_path, folder)
        if not os.path.isdir(folder_path):
            continue
        if not is_manga_folder(folder_path):
            continue

        rel_path = os.path.join(selected_path, folder)
        thumb_path = os.path.join(THUMB_DIR, rel_path + ".jpg")
        thumb = f"/thumb/{(rel_path + '.jpg').replace('\\', '/')}" if os.path.exists(thumb_path) else None

        mangas.append({
            "name": folder,
            "thumb": thumb,
            "path": rel_path
        })

    return render_template("index.html", mangas=mangas, tree=TREE_CACHE, selected=selected_path)

@index_bp.route("/refresh_tree", methods=["POST"])
def refresh_tree():
    global TREE_CACHE

    def rebuild():
        global TREE_CACHE
        TREE_CACHE = build_tree(BASE_DIR)
        save_tree_cache(TREE_CACHE)

    # chạy rebuild trong thread riêng để không block request
    thread = threading.Thread(target=rebuild)
    thread.start()

    return jsonify({"message": "rebuilding started"})

@index_bp.route("/refresh_status")
def refresh_status():
    # nếu TREE_CACHE đã có thì coi như done
    done = TREE_CACHE is not None
    return jsonify({"done": done})
