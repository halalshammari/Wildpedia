from pathlib import Path
import argparse

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

def main():
    parser = argparse.ArgumentParser(description="عرض مجلدات الصور وعدد الصور داخل كل فئة.")
    parser.add_argument("--root", default="data/raw", help="مجلد الداتاسيت بعد فك الضغط")
    args = parser.parse_args()

    root = Path(args.root)
    if not root.exists():
        raise SystemExit(f"المجلد غير موجود: {root.resolve()}")

    found = []
    for folder in root.rglob("*"):
        if folder.is_dir():
            count = sum(1 for f in folder.iterdir()
                        if f.is_file() and f.suffix.lower() in IMAGE_EXTS)
            if count:
                found.append((folder, count))

    if not found:
        print("لم أجد صوراً مباشرة داخل مجلدات الفئات. تأكد من فك ضغط الملف.")
        return

    print(f"وجدت {len(found)} مجلدات تحتوي صوراً:\n")
    for folder, count in sorted(found, key=lambda x: str(x[0]).lower()):
        print(f"{folder}  ->  {count} صورة")

if __name__ == "__main__":
    main()
