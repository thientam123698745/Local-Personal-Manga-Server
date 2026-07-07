import os
import re
from flask import Blueprint, render_template, send_from_directory, abort, request

reader_bp = Blueprint('reader', __name__)

BASE_DIR = r"F:\SharedFolder\Nightview\PdfPic"


# ✅ natural sort
def natural_sort_key(s):
    return [int(t) if t.isdigit() else t.lower()
            for t in re.split(r'(\d+)', s)]


# ✅ serve ảnh (HỖ TRỢ PATH NHIỀU CẤP)
@reader_bp.route('/image/<path:filename>')
def serve_image(filename):
    return send_from_directory(BASE_DIR, filename)


# ✅ lấy danh sách chap
def get_chapter_folders(manga_path):
    chapters = []

    for name in os.listdir(manga_path):
        full = os.path.join(manga_path, name)

        if os.path.isdir(full):
            if name.isdigit() or (name.startswith("(") and name.endswith(")") and name[1:-1].isdigit()):
                chapters.append(name)

    return sorted(chapters, key=natural_sort_key)


# ✅ lấy ảnh
def get_images(folder_path):
    IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp")

    files = [
        f for f in os.listdir(folder_path)
        if f.lower().endswith(IMAGE_EXT)
    ]

    return sorted(files, key=natural_sort_key)


# ✅ route đọc manga (HỖ TRỢ PATH)

@reader_bp.route("/manga/<path:manga_path>")
def read_manga(manga_path):

    full_path = os.path.join(BASE_DIR, manga_path)


    if not os.path.exists(full_path):
        abort(404)

    chapters = get_chapter_folders(full_path)

    selected_chap = request.args.get("chap")

    images = []
    current_chap = None

    if chapters:
        # ✅ chọn chap
        if selected_chap in chapters:
            current_chap = selected_chap
        else:
            current_chap = chapters[0]

        chap_path = os.path.join(full_path, current_chap)

        images = [
            f"{manga_path}/{current_chap}/{img}"
            for img in get_images(chap_path)
        ]

    else:
        # ✅ manga 1 chap
        images = [
            f"{manga_path}/{img}"
            for img in get_images(full_path)
        ]

    return render_template(
        "reader.html",
        manga_name=manga_path,
        images=images,
        chapters=chapters,
        current_chap=current_chap
    )