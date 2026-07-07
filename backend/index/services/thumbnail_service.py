import os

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