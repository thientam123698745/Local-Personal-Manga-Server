import os
import shutil

root_dir = r"F:\SharedFolder\Nightview\PdfPic\._process"
MAX_SIZE = 50 * 1024 * 1024  # 50 MB

def get_file_size(path):
    return os.path.getsize(path)

def auto_sort_images():
    # Duyệt qua các thư mục con cấp 1
    for sub in os.listdir(root_dir):
        sub_path = os.path.join(root_dir, sub)
        if not os.path.isdir(sub_path):
            continue

        # Lấy danh sách file ảnh
        files = [f for f in os.listdir(sub_path)
                 if f.lower().endswith(('.jpg', '.jpeg', '.png'))
                 and os.path.splitext(f)[0].isdigit()
                 and os.path.splitext(f)[0] != "0"]

        # Sắp xếp theo số nguyên từ tên file
        files.sort(key=lambda x: int(os.path.splitext(x)[0]))

        folder_index = 1
        current_size = 0
        target_folder = os.path.join(sub_path, str(folder_index))
        os.makedirs(target_folder, exist_ok=True)

        for img in files:
            img_path = os.path.join(sub_path, img)
            size = get_file_size(img_path)

            # Nếu vượt quá 50 MB thì tạo thư mục mới
            if current_size + size > MAX_SIZE:
                folder_index += 1
                current_size = 0
                target_folder = os.path.join(sub_path, str(folder_index))
                os.makedirs(target_folder, exist_ok=True)

            shutil.move(img_path, os.path.join(target_folder, img))
            current_size += size

if __name__ == "__main__":
    auto_sort_images()
