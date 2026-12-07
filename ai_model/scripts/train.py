from pathlib import Path
import argparse
import copy
import csv
import json
import os
import random

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets, transforms, models
from torchvision.models import ResNet18_Weights

def set_seed(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

def build_transforms():
    mean = [0.485, 0.456, 0.406]
    std = [0.229, 0.224, 0.225]

    train_tfms = transforms.Compose([
        transforms.RandomResizedCrop(224, scale=(0.75, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.10),
        transforms.ToTensor(),
        transforms.Normalize(mean, std),
    ])

    eval_tfms = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean, std),
    ])
    return train_tfms, eval_tfms

def run_epoch(model, loader, criterion, device, optimizer=None):
    training = optimizer is not None
    model.train(training)
    total_loss, total_correct, total = 0.0, 0, 0

    for images, labels in loader:
        images = images.to(device)
        labels = labels.to(device)

        if training:
            optimizer.zero_grad(set_to_none=True)

        with torch.set_grad_enabled(training):
            outputs = model(images)
            loss = criterion(outputs, labels)
            if training:
                loss.backward()
                optimizer.step()

        batch_size = labels.size(0)
        total_loss += loss.item() * batch_size
        total_correct += (outputs.argmax(1) == labels).sum().item()
        total += batch_size

    return total_loss / max(total, 1), total_correct / max(total, 1)

def main():
    parser = argparse.ArgumentParser(description="تدريب ResNet18 على Wildpedia.")
    parser.add_argument("--data", default="data/processed")
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    set_seed(args.seed)
    data_dir = Path(args.data)
    model_dir = Path("models")
    model_dir.mkdir(parents=True, exist_ok=True)

    if not all((data_dir / s).exists() for s in ("train", "val", "test")):
        raise SystemExit("لم أجد train/val/test. شغّل scripts/prepare_data.py أولاً.")

    train_tfms, eval_tfms = build_transforms()
    train_ds = datasets.ImageFolder(data_dir / "train", transform=train_tfms)
    val_ds = datasets.ImageFolder(data_dir / "val", transform=eval_tfms)
    test_ds = datasets.ImageFolder(data_dir / "test", transform=eval_tfms)

    if train_ds.class_to_idx != val_ds.class_to_idx or train_ds.class_to_idx != test_ds.class_to_idx:
        raise SystemExit("ترتيب الفئات مختلف بين train/val/test. أعد تشغيل prepare_data.py.")

    class_names = train_ds.classes
    if len(class_names) != 50:
        raise SystemExit(f"المطلوب 50 فئة، لكن وجدت {len(class_names)}.")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"الجهاز المستخدم: {device}")
    if device.type == "cuda":
        print(f"كرت الشاشة: {torch.cuda.get_device_name(0)}")
    else:
        print("لم يتم العثور على CUDA؛ سيتم التدريب على CPU. يمكن نقل التدريب إلى Google Colab.")

    num_workers = 0 if os.name == "nt" else 2
    pin_memory = device.type == "cuda"

    train_loader = DataLoader(
        train_ds, batch_size=args.batch_size, shuffle=True,
        num_workers=num_workers, pin_memory=pin_memory
    )
    val_loader = DataLoader(
        val_ds, batch_size=args.batch_size, shuffle=False,
        num_workers=num_workers, pin_memory=pin_memory
    )
    test_loader = DataLoader(
        test_ds, batch_size=args.batch_size, shuffle=False,
        num_workers=num_workers, pin_memory=pin_memory
    )

    # Transfer Learning: نستخدم أوزان ImageNet، وندرب layer4 وطبقة التصنيف الجديدة.
    model = models.resnet18(weights=ResNet18_Weights.DEFAULT)
    for param in model.parameters():
        param.requires_grad = False
    for param in model.layer4.parameters():
        param.requires_grad = True

    model.fc = nn.Linear(model.fc.in_features, len(class_names))
    model = model.to(device)

    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)
    optimizer = torch.optim.AdamW([
        {"params": model.layer4.parameters(), "lr": 1e-4},
        {"params": model.fc.parameters(), "lr": 1e-3},
    ], weight_decay=1e-4)

    best_val_acc = -1.0
    best_state = copy.deepcopy(model.state_dict())
    patience, patience_limit = 0, 4
    history = []

    for epoch in range(1, args.epochs + 1):
        train_loss, train_acc = run_epoch(
            model, train_loader, criterion, device, optimizer
        )
        val_loss, val_acc = run_epoch(
            model, val_loader, criterion, device
        )

        history.append({
            "epoch": epoch,
            "train_loss": train_loss,
            "train_accuracy": train_acc,
            "val_loss": val_loss,
            "val_accuracy": val_acc,
        })

        print(
            f"Epoch {epoch:02d}/{args.epochs} | "
            f"train loss={train_loss:.4f} acc={train_acc:.4f} | "
            f"val loss={val_loss:.4f} acc={val_acc:.4f}"
        )

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_state = copy.deepcopy(model.state_dict())
            patience = 0
            torch.save({
                "model_state_dict": best_state,
                "class_names": class_names,
                "architecture": "resnet18",
                "input_size": 224,
            }, model_dir / "best_model.pth")
        else:
            patience += 1

        if patience >= patience_limit:
            print("Early stopping: لم تتحسن دقة validation.")
            break

    model.load_state_dict(best_state)
    test_loss, test_acc = run_epoch(model, test_loader, criterion, device)

    with (model_dir / "training_history.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(history[0].keys()))
        writer.writeheader()
        writer.writerows(history)

    (model_dir / "class_names.json").write_text(
        json.dumps(class_names, indent=2), encoding="utf-8"
    )

    metrics = {
        "architecture": "ResNet18",
        "classes": len(class_names),
        "best_validation_accuracy": best_val_acc,
        "test_top1_accuracy": test_acc,
        "test_loss": test_loss,
        "device": str(device),
        "epochs_completed": len(history),
        "target_top1_accuracy_from_SRS": 0.80,
        "target_met": bool(test_acc >= 0.80),
    }
    (model_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )

    print("\nانتهى التدريب.")
    print(f"Best validation accuracy: {best_val_acc:.2%}")
    print(f"Test Top-1 accuracy:      {test_acc:.2%}")
    print(f"هدف SRS (80%):            {'تم تحقيقه' if test_acc >= 0.80 else 'لم يتحقق بعد'}")
    print(f"تم حفظ النموذج في: {model_dir / 'best_model.pth'}")

if __name__ == "__main__":
    main()
