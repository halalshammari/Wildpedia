from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms


MODEL_PATH = Path(__file__).resolve().parent / "models" / "best_model.pth"


class AnimalClassifier:

    def __init__(self, model_path=MODEL_PATH, threshold=0.60):

        if not 0 <= threshold <= 1:
            raise ValueError("Threshold must be between 0 and 1.")

        self.threshold = threshold
        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        checkpoint = torch.load(
            model_path,
            map_location=self.device,
            weights_only=True
        )

        self.class_names = checkpoint["class_names"]

        self.model = models.resnet18(weights=None)

        self.model.fc = nn.Linear(
            self.model.fc.in_features,
            len(self.class_names)
        )

        self.model.load_state_dict(
            checkpoint["model_state_dict"]
        )

        self.model.to(self.device)
        self.model.eval()

        self.preprocess = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

    def predict(self, image):

        if not isinstance(image, Image.Image):
            with Image.open(image) as img:
                image = img.convert("RGB")
        else:
            image = image.convert("RGB")

        tensor = self.preprocess(image).unsqueeze(0)
        tensor = tensor.to(self.device)

        with torch.no_grad():
            probabilities = torch.softmax(
                self.model(tensor), dim=1
            )[0]

            confidence, index = probabilities.max(dim=0)

        score = confidence.item()
        animal = self.class_names[index.item()]
        recognized = score >= self.threshold

        return {
            "animal": animal if recognized else None,
            "confidence": round(score * 100, 2),
            "recognized": recognized,
            "status": "recognized" if recognized else "low_confidence"
        }
