import os

def is_manga_folder(path):
    IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp")
    try:
        with os.scandir(path) as entries:
            files = [e.name for e in entries if not e.name.startswith("._")]
    except:
        return False

    if any(f.lower().endswith(IMAGE_EXT) for f in files):
        return True

    for f in files:
        full = os.path.join(path, f)
        if os.path.isdir(full) and (f.isdigit() or (f.startswith("(") and f.endswith(")") and f[1:-1].isdigit())):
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
        if is_manga_folder(full) or has_manga_in_subtree(full):
            return True
    return False

def get_manga_in_folder(relative_path, BASE_DIR):
    path = os.path.join(BASE_DIR, relative_path)
    mangas = []
    if not os.path.exists(path):
        return mangas
    for name in os.listdir(path):
        full = os.path.join(path, name)
        if os.path.isdir(full) and is_manga_folder(full):
            mangas.append({"name": name, "path": os.path.join(relative_path, name)})
    return mangas

