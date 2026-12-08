"""Check the actual trained model before starting the web demo."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ai_model.setup_model import MODEL_DIR, model_resource, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', type=Path, default=ROOT / 'frontend/public/animals/lion.jpg')
    args = parser.parse_args()
    resource = model_resource()
    if not verify(MODEL_DIR / resource['name'], resource):
        raise SystemExit('Missing or invalid model. From the repository root run: python ai_model/setup_model.py')
    try:
        from ai_model.classifier import AnimalClassifier
        result = AnimalClassifier().predict(args.image)
    except ImportError as exc:
        raise SystemExit("AI libraries could not load. In the backend's Python environment run: "
                         'python -m pip install -r backend/requirements.txt\n'
                         f'Details: {exc}') from exc
    except Exception as exc:
        raise SystemExit(f'Real model check failed ({type(exc).__name__}): {exc}') from exc
    print(json.dumps(result, indent=2))
    print('Real model loaded and predicted successfully. This is a smoke check, not an accuracy evaluation.')


if __name__ == '__main__':
    main()
