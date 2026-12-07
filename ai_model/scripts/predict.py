from pathlib import Path
import argparse
import json

import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms

def safe_load(path, device):
    try:
        return torch.load(path, map_location=device, weights_only=True)
    except TypeError:
        return torch.load(path, map_location=device)

def main():
    parser = argparse.ArgumentParser(description="اختبار صورة حيوان باستخدام نموذج Wildpedia.")
    parser.add_argument("image", help="مسار الصورة")
    parser.add_argument("--model", default="models/best_model.pth")
    parser.add_argument("--threshold", type=float, default=0.60)
    args = parser.parse_args()

    model_path = Path(args.model)
    image_path = Path(args.image)
    if not model_path.exists():
        raise SystemExit("لم أجد models/best_model.pth. درّب النموذج أولاً.")
    if not image_path.exists():
        raise SystemExit(f"الصورة غير موجودة: {image_path}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    checkpoint = safe_load(model_path, device)
    class_names = checkpoint["class_names"]

    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, len(class_names))
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(device)
    model.eval()

    preprocess = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        ),
    ])

    image = Image.open(image_path).convert("RGB")
    tensor = preprocess(image).unsqueeze(0).to(device)

    with torch.no_grad():
        probabilities = torch.softmax(model(tensor), dim=1)[0]
        confidence, index = probabilities.max(dim=0)

    name = class_names[index.item()]
    score = confidence.item()

    print(f"Prediction: {name}")
    print(f"Confidence: {score:.2%}")
    if score < args.threshold:
        print("Status: LOW CONFIDENCE — لا تعرض النتيجة كتعرف موثوق.")
    else:
        print("Status: RECOGNIZED — نتيجة النموذج تجاوزت العتبة الأولية.")

    print("\nتنبيه: confidence ليست ضماناً لصحة التنبؤ، والعتبة 0.60 أولية ويجب معايرتها على validation.")

if __name__ == "__main__":
    main()
