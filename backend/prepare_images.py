
from pathlib import Path
from PIL import Image, ImageOps
from sqlalchemy import text
from database import engine

ROOT = Path(__file__).resolve().parent

SOURCE = Path(input("Enter animal dataset folder path: ").strip().strip('"'))
DESTINATION = ROOT.parent / "frontend" / "public" / "animals"

DESTINATION.mkdir(parents=True, exist_ok=True)

with engine.connect() as connection:
    animals = connection.execute(
        text("SELECT common_name FROM species")
    ).scalars().all()

saved = 0
missing = []

for animal in animals:
    name = animal.lower().strip()

    folders = [
        folder for folder in SOURCE.rglob("*")
        if folder.is_dir()
        and folder.name.lower() == name
    ]

    success = False

    for folder in folders:
        images = sorted([
            file for file in folder.iterdir()
            if file.suffix.lower() in
            (".jpg", ".jpeg", ".png", ".webp")
        ])

        for image_path in images:
            try:
                with Image.open(image_path) as img:
                    img = ImageOps.exif_transpose(img)
                    img = img.convert("RGB")
                    img.thumbnail((800, 600))

                    img.save(
                        DESTINATION / f"{name}.jpg",
                        quality=85,
                        optimize=True
                    )

                print(f"[OK] {name}")
                saved += 1
                success = True
                break

            except Exception:
                continue

        if success:
            break

    if not success:
        missing.append(name)
        print(f"[MISSING] {name}")

print(f"\nImages saved: {saved}/{len(animals)}")
print("Missing images:", missing)
