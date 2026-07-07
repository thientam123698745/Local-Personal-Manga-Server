import os
import shutil

# Thư mục gốc chứa các thư mục con
origin_dir = r"F:\SharedFolder\Nightview\PdfPic\OriginPdf"
# Thư mục đích
target_dir = r"F:\SharedFolder\Nightview\PdfPic\._process"

# Đảm bảo thư mục đích tồn tại
os.makedirs(target_dir, exist_ok=True)

# Duyệt qua tất cả thư mục con trong origin_dir
for folder_name in os.listdir(origin_dir):
    folder_path = os.path.join(origin_dir, folder_name)
    
    if os.path.isdir(folder_path):
        # Đếm số lượng file ảnh trong thư mục
        image_count = sum(
            1 for f in os.listdir(folder_path)
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff"))
        )
        
        # Nếu số lượng ảnh > 100 thì di chuyển thư mục
        if image_count > 100:
            dest_path = os.path.join(target_dir, folder_name)
            print(f"Di chuyển {folder_path} -> {dest_path}")
            shutil.move(folder_path, dest_path)
