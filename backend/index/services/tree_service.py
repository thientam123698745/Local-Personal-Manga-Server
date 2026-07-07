import os
from config import BASE_DIR
from backend.index.services.manga_service import is_manga_folder, has_manga_in_subtree

def build_tree(base_path):
    tree = []
    try:
        names = sorted(os.listdir(base_path))
    except:
        return tree
    for name in names:
        if name.startswith("._"):
            continue
        full = os.path.join(base_path, name)
        if not os.path.isdir(full) or is_manga_folder(full) or not has_manga_in_subtree(full):
            continue
        children = build_tree(full)
        tree.append({"name": name, "path": os.path.relpath(full, BASE_DIR), "children": children})
    return tree
