from pathlib import Path
from PIL import Image
import argparse
import csv
import json
import random
import shutil

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

def read_classes(path: Path):
    classes = [line.strip().lower() for line in path.read_text(encoding="utf-8").splitlines()
               if line.strip() and not line.strip().startswith("#")]
    classes = sorted(set(classes))
    if len(classes) != 50:
        raise ValueError(f"ملف الفئات يجب أن يحتوي 50 اسماً فريداً بالضبط؛ الموجود: {len(classes)}")
    return classes

def find_class_root(source: Path, wanted_classes):
    candidates = [source]
    candidates.extend(p for p in source.rglob("*") if p.is_dir())

    best = None
    best_matches = -1
    wanted = set(wanted_classes)

    for folder in candidates:
        try:
            child_dirs = {p.name.lower() for p in folder.iterdir() if p.is_dir()}
        except PermissionError:
            continue
        matches = len(wanted.intersection(child_dirs))
        if matches > best_matches:
            best, best_matches = folder, matches
        if wanted.issubset(child_dirs):
            return folder

    missing = sorted(wanted - ({p.name.lower() for p in best.iterdir() if p.is_dir()} if best else set()))
    raise FileNotFoundError(
        "لم أجد مجلداً يحتوي كل الفئات المطلوبة مباشرة.\n"
        f"أفضل مسار تم العثور عليه: {best} (تطابق {best_matches}/50)\n"
        f"الفئات غير الموجودة فيه: {', '.join(missing[:20])}\n"
        "استخدم --source لتحديد المجلد الصحيح الذي يحتوي مجلدات الحيوانات."
    )

def valid_images(folder: Path):
    images = []
    for path in folder.iterdir():
        if path.is_file() and path.suffix.lower() in IMAGE_EXTS:
            try:
                with Image.open(path) as im:
                    im.verify()
                images.append(path)
            except Exception:
                print(f"تجاهلت صورة تالفة: {path.name}")
    return sorted(images)

def main():
    parser = argparse.ArgumentParser(description="تقسيم 50 فئة إلى train/val/test.")
    parser.add_argument("--source", default="data/raw")
    parser.add_argument("--output", default="data/processed")
    parser.add_argument("--classes", default="data/class_names.txt")
    parser.add_argument("--train-ratio", type=float, default=0.70)
    parser.add_argument("--val-ratio", type=float, default=0.15)
    parser.add_argument("--test-ratio", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if abs(args.train_ratio + args.val_ratio + args.test_ratio - 1.0) > 1e-6:
        raise ValueError("مجموع نسب train وval وtest يجب أن يساوي 1.")

    source = Path(args.source)
    output = Path(args.output)
    classes_file = Path(args.classes)

    if not source.exists():
        raise SystemExit(f"مجلد المصدر غير موجود: {source.resolve()}")
    if not classes_file.exists():
        raise SystemExit(f"ملف الفئات غير موجود: {classes_file.resolve()}")

    classes = read_classes(classes_file)
    class_root = find_class_root(source, classes)
    print(f"مجلد الفئات الذي تم العثور عليه: {class_root.resolve()}")

    if output.exists():
        shutil.rmtree(output)
    for split in ("train", "val", "test"):
        for name in classes:
            (output / split / name).mkdir(parents=True, exist_ok=True)

    rng = random.Random(args.seed)
    rows = []

    for class_name in classes:
        class_dir = class_root / class_name
        images = valid_images(class_dir)
        if len(images) < 10:
            raise ValueError(
                f"الفئة {class_name} فيها {len(images)} صورة سليمة فقط. "
                "نحتاج 10 على الأقل للتقسيم الأولي."
            )

        rng.shuffle(images)
        n = len(images)
        n_test = max(1, round(n * args.test_ratio))
        n_val = max(1, round(n * args.val_ratio))
        n_train = n - n_val - n_test
        if n_train < 1:
            raise ValueError(f"عدد الصور غير كافٍ للفئة: {class_name}")

        splits = {
            "train": images[:n_train],
            "val": images[n_train:n_train + n_val],
            "test": images[n_train + n_val:]
        }

        for split_name, split_images in splits.items():
            for index, src in enumerate(split_images, start=1):
                dest_name = f"{class_name}_{index:05d}{src.suffix.lower()}"
                shutil.copy2(src, output / split_name / class_name / dest_name)
            rows.append({
                "class_name": class_name,
                "split": split_name,
                "images": len(split_images)
            })

        print(f"{class_name:16s} total={n:4d} | train={n_train:4d} val={n_val:4d} test={n_test:4d}")

    with (output / "split_summary.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["class_name", "split", "images"])
        writer.writeheader()
        writer.writerows(rows)

    (output / "class_names.json").write_text(
        json.dumps(classes, indent=2), encoding="utf-8"
    )

    print("\nاكتمل التقسيم بنجاح.")
    print(f"النتيجة محفوظة في: {output.resolve()}")
    print("افحص split_summary.csv للتأكد من توزيع الصور.")

if __name__ == "__main__":
    main()
