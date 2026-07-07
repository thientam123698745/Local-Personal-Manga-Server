import os
from PIL import Image

BASE_DIR = r"F:\New folder\Doremon Truyện Dài\PDF"
THUMB_DIR = os.path.join(BASE_DIR, "._thumbs")
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp")

SKIP_EXISTING = True


def is_valid_folder(name):
    return not name.startswith("._")

def get_first_image(folder):
    # sort theo số nếu tên file bắt đầu bằng số, nếu không thì sort theo tên
    def file_key(name):
        base, ext = os.path.splitext(name)
        return int(base) if base.isdigit() else float('inf')

    files = [f for f in os.listdir(folder) if f.lower().endswith(IMAGE_EXTS)]
    if not files:
        return None

    files.sort(key=file_key)
    return os.path.join(folder, files[0])



def is_manga_folder(folder):
    # Nếu có ảnh trực tiếp trong thư mục
    if get_first_image(folder):
        return True

    # Nếu có thư mục con hợp lệ dạng số hoặc (số) và trong đó có ảnh
    for name in os.listdir(folder):
        full = os.path.join(folder, name)
        if os.path.isdir(full) and is_valid_folder(name):
            n = name.strip("()")
            if n.isdigit() and get_first_image(full):
                return True

    return False


def find_thumbnail_source(manga_path):
    # Nếu có ảnh trực tiếp thì dùng luôn
    img = get_first_image(manga_path)
    if img:
        return img

    # Nếu không, tìm thư mục con số nhỏ nhất có ảnh
    subfolders = []
    for name in os.listdir(manga_path):
        full = os.path.join(manga_path, name)
        if os.path.isdir(full) and is_valid_folder(name):
            subfolders.append(name)

    def folder_key(name):
        n = name.strip("()")
        return int(n) if n.isdigit() else 999999

    subfolders = sorted(subfolders, key=folder_key)

    for name in subfolders:
        n = name.strip("()")
        if n.isdigit():
            sub_path = os.path.join(manga_path, name)
            img = get_first_image(sub_path)
            if img:
                return img

    return None


def create_thumbnail(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    try:
        with Image.open(src) as img:
            img.thumbnail((300, 300))
            img.convert("RGB").save(dst, "JPEG", quality=85)
    except Exception as e:
        print(f"❌ Error: {src} -> {e}")


def scan_all():
    for root, dirs, files in os.walk(BASE_DIR):
        dirs[:] = [d for d in dirs if is_valid_folder(d)]

        if not is_valid_folder(os.path.basename(root)):
            continue

        if is_manga_folder(root):
            rel_path = os.path.relpath(root, BASE_DIR)
            thumb_path = os.path.join(THUMB_DIR, rel_path + ".jpg")

            if SKIP_EXISTING and os.path.exists(thumb_path):
                print(f"⏭️ Skip: {rel_path}")
                dirs.clear()
                continue

            src_img = find_thumbnail_source(root)
            if not src_img:
                print(f"⚠️ No image: {rel_path}")
                dirs.clear()
                continue

            print(f"✅ Create: {rel_path}")
            create_thumbnail(src_img, thumb_path)

            # chặn scan tiếp subfolder
            dirs.clear()


if __name__ == "__main__":
    scan_all()
