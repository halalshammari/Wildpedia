"""Download the team's external checkpoint and verify it before installation.

Run from the repository root: python ai_model/setup_model.py
This downloads model weights only, never the training dataset.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import urlopen


MODEL_DIR = Path(__file__).resolve().parent / "models"


def model_resource():
    resources = json.loads((MODEL_DIR / "resources.json").read_text())
    return next(item for item in resources if item["name"] == "best_model.pth")


def verify(path, resource):
    if not path.is_file() or path.stat().st_size != resource["bytes"]:
        return False
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest() == resource["sha256"]


def install_model(destination=None, resource=None, opener=urlopen, progress=None):
    resource = resource or model_resource()
    destination = Path(destination) if destination else MODEL_DIR / resource["name"]
    if verify(destination, resource):
        return destination
    file_id = parse_qs(urlparse(resource["url"]).query)["id"][0]
    # The normal Drive URL can return a virus-scan confirmation HTML page for
    # this 43 MiB file. Use its download endpoint; still verify every byte below.
    url = "https://drive.usercontent.google.com/download?" + urlencode({
        "id": file_id, "export": "download", "confirm": "t",
    })
    destination.parent.mkdir(parents=True, exist_ok=True)
    pending = None
    try:
        with opener(url, timeout=60) as response:
            if "text/html" in response.headers.get("Content-Type", "").lower():
                raise RuntimeError("Google Drive returned a web page, not model weights. Check sharing/access.")
            with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=".download", delete=False) as output:
                pending = Path(output.name)
                total = 0
                next_update = 5 * 1024 * 1024
                while chunk := response.read(1024 * 1024):
                    total += len(chunk)
                    if total > resource["bytes"]:
                        raise RuntimeError("Downloaded model exceeds the expected size.")
                    output.write(chunk)
                    if progress and total >= next_update:
                        progress(total, resource["bytes"])
                        next_update = total + 5 * 1024 * 1024
        if not verify(pending, resource):
            raise RuntimeError("Model size or SHA-256 does not match the team's verified checkpoint.")
        # Leave any existing file untouched until the replacement is fully verified.
        os.replace(pending, destination)
        return destination
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the installed weights without downloading")
    args = parser.parse_args()
    resource = model_resource()
    destination = MODEL_DIR / resource["name"]
    try:
        if args.check:
            if not verify(destination, resource):
                raise RuntimeError("Model is missing or invalid. Run: python ai_model/setup_model.py")
        else:
            print("Preparing the verified trained model (44.9 MB). No retraining is needed.", flush=True)
            install_model(progress=lambda done, total: print(
                f"Downloaded {done / 1024 / 1024:.0f} / {total / 1024 / 1024:.0f} MiB", flush=True))
        print(f"Model verified: {destination}")
    except Exception as exc:
        raise SystemExit(f"Model setup failed: {exc}") from exc


if __name__ == "__main__":
    main()
