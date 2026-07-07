import os
from pathlib import Path
from PIL import Image
from PyPDF2 import PdfMerger
from natsort import natsorted

root_dir = Path(r"F:\SharedFolder\Nightview\PdfPic\Ai_Generated\._temp")
output_root = root_dir / "._PDF"

def images_to_pdf(image_files, output_pdf, bookmarks=None):
    merger = PdfMerger()
    temp_files = []

    for img_file in image_files:
        try:
            img = Image.open(img_file)
            if img.mode != "RGB":
                img = img.convert("RGB")

            temp_path = str(img_file) + "_temp.pdf"
            img.save(temp_path, "PDF")
            temp_files.append(temp_path)

            merger.append(temp_path)

        except Exception as e:
            print(f"⚠️ Bỏ qua ảnh lỗi: {img_file} ({e})")

    # Thêm bookmark cho mỗi thư mục con (nếu có)
    if bookmarks:
        for name, page_num in bookmarks:
            merger.add_outline_item(name, page_number=page_num)

    if merger.pages:
        output_pdf.parent.mkdir(parents=True, exist_ok=True)
        merger.write(str(output_pdf))
        merger.close()

    # Xóa file tạm
    for f in temp_files:
        try:
            os.remove(f)
        except Exception:
            pass

def process_folder(folder, relative_output):
    image_files = natsorted([f for f in folder.glob("*.jpg")] +
                            [f for f in folder.glob("*.png")] +
                            [f for f in folder.glob("*.webp")])
    subfolders = natsorted([d for d in folder.iterdir() if d.is_dir()])

    output_pdf = output_root / relative_output / f"{folder.name}.pdf"

    if image_files and not subfolders:
        images_to_pdf(image_files, output_pdf)
    elif subfolders:
        all_images = []
        bookmarks = []
        current_page = 0
        for sub in subfolders:
            chap_images = natsorted([f for f in sub.glob("*.jpg")] +
                                    [f for f in sub.glob("*.png")])
            if chap_images:
                bookmarks.append((sub.name, current_page))
                all_images.extend(chap_images)
                current_page += len(chap_images)
        images_to_pdf(all_images, output_pdf, bookmarks)

def main():
    folders = []
    for item in root_dir.iterdir():
        if item.is_dir():
            if item.name.startswith("._"):
                continue
            elif item.name.startswith("Grouped_"):
                for sub in item.iterdir():
                    if sub.is_dir():
                        rel_path = Path(item.name)
                        folders.append((sub, rel_path))
            else:
                folders.append((item, Path()))

    total = len(folders)
    done = 0

    for folder, rel_path in folders:
        process_folder(folder, rel_path)
        done += 1
        print(f"📊 Tiến độ: {done}/{total} PDF đã tạo")


if __name__ == "__main__":
    main()
