import os
import json

# Đường dẫn gốc
base_path = r"F:\SharedFolder\Nightview\PdfPic\._process"

# Danh sách lưu tên thư mục sau khi bỏ hậu tố
cleaned_dirs = []

# Duyệt qua tất cả thư mục con
for dir_name in os.listdir(base_path):
    full_path = os.path.join(base_path, dir_name)
    if os.path.isdir(full_path):
        # Bỏ hậu tố _AutoSort nếu có
        if dir_name.endswith("_AutoSort"):
            new_name = dir_name[:-len("_AutoSort")]
        else:
            new_name = dir_name

        cleaned_dirs.append(new_name)

# Ghi ra file JSON
output_file = os.path.join(base_path, "processed_dirs.json")
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(cleaned_dirs, f, ensure_ascii=False, indent=4)

print(f"Đã ghi danh sách thư mục vào {output_file}")
