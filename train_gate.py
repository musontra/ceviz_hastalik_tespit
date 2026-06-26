"""
train_gate.py
─────────────
AŞAMA-1 "GATE" modelini eğitir:  Bu görüntü bir CEVİZ YAPRAĞI mı, değil mi?

  • POZİTİF (walnut_leaf)     : data/train/*  (mevcut 5 hastalık sınıfının TÜMÜ)
  • NEGATİF (not_walnut_leaf) : data/negative/*  (download_negatives.py ile hazırlanır)

Çıktı:
  • models/best_model_gate.pth
  • models/gate_class_names.json   -> ["not_walnut_leaf", "walnut_leaf"]
  • models/graph_gate.png, models/results_gate.json

Çıkarımda backend bu modeli ÖNCE çalıştırır; "walnut_leaf" değilse hastalık
modeli hiç çalışmadan görüntü reddedilir.

Kullanım:
    python train_gate.py
"""

import os
import json
import time
import random

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models
from PIL import Image
from tqdm import tqdm
import matplotlib.pyplot as plt

# ─── AYARLAR ────────────────────────────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
POS_DIR   = os.path.join(BASE_DIR, "data", "train")      # ceviz yaprakları (pozitif)
NEG_DIR   = os.path.join(BASE_DIR, "data", "negative")   # ceviz olmayanlar (negatif)
MODEL_DIR = os.path.join(BASE_DIR, "models")

IMG_SIZE   = 224
BATCH_SIZE = 32
EPOCHS     = 15
LR         = 0.001
VAL_SPLIT  = 0.15
TEST_SPLIT = 0.15

# Sınıf sırası SABİT: index 0 = not_walnut_leaf, index 1 = walnut_leaf
CLASS_NAMES = ["not_walnut_leaf", "walnut_leaf"]
IMG_EXTS    = (".jpg", ".jpeg", ".png", ".bmp", ".webp", ".JPEG", ".JPG")

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Kullanılan cihaz: {DEVICE}")

random.seed(42)
torch.manual_seed(42)


# ─── VERİ DÖNÜŞÜMLERİ ───────────────────────────────────────────────────────
train_transforms = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomVerticalFlip(),
    transforms.RandomRotation(20),
    transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.3),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

eval_transforms = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


# ─── DOSYA LİSTESİ TOPLAMA ──────────────────────────────────────────────────
def collect(root: str):
    paths = []
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if fn.endswith(IMG_EXTS):
                paths.append(os.path.join(dirpath, fn))
    return paths


pos_paths = collect(POS_DIR)   # label 1
neg_paths = collect(NEG_DIR)   # label 0
print(f"Pozitif (ceviz yaprağı): {len(pos_paths)}")
print(f"Negatif (ceviz değil)  : {len(neg_paths)}")
if len(neg_paths) == 0:
    raise SystemExit("Negatif veri yok! Önce:  python download_negatives.py")


def split(paths, label):
    random.shuffle(paths)
    n = len(paths)
    n_test = int(n * TEST_SPLIT)
    n_val  = int(n * VAL_SPLIT)
    test  = [(p, label) for p in paths[:n_test]]
    val   = [(p, label) for p in paths[n_test:n_test + n_val]]
    train = [(p, label) for p in paths[n_test + n_val:]]
    return train, val, test


pos_tr, pos_va, pos_te = split(pos_paths, 1)
neg_tr, neg_va, neg_te = split(neg_paths, 0)

train_items = pos_tr + neg_tr
val_items   = pos_va + neg_va
test_items  = pos_te + neg_te
random.shuffle(train_items)

print(f"\nEğitim: {len(train_items)} | Doğrulama: {len(val_items)} | Test: {len(test_items)}")


# ─── DATASET ────────────────────────────────────────────────────────────────
class GateDataset(Dataset):
    def __init__(self, items, transform):
        self.items = items
        self.transform = transform

    def __len__(self):
        return len(self.items)

    def __getitem__(self, idx):
        path, label = self.items[idx]
        try:
            img = Image.open(path).convert("RGB")
        except Exception:
            img = Image.new("RGB", (IMG_SIZE, IMG_SIZE))
        return self.transform(img), label


train_loader = DataLoader(GateDataset(train_items, train_transforms),
                          batch_size=BATCH_SIZE, shuffle=True,  num_workers=0, pin_memory=True)
val_loader   = DataLoader(GateDataset(val_items,   eval_transforms),
                          batch_size=BATCH_SIZE, shuffle=False, num_workers=0, pin_memory=True)
test_loader  = DataLoader(GateDataset(test_items,  eval_transforms),
                          batch_size=BATCH_SIZE, shuffle=False, num_workers=0, pin_memory=True)


# ─── MODEL (hastalık modeliyle aynı mimari, 2 çıkış) ────────────────────────
def get_gate_model(num_classes=2):
    model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
    for param in model.features.parameters():
        param.requires_grad = False
    model.classifier = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(model.classifier[1].in_features, 256),
        nn.ReLU(),
        nn.Dropout(0.2),
        nn.Linear(256, num_classes),
    )
    return model


model = get_gate_model(len(CLASS_NAMES)).to(DEVICE)
print(f"\nGate modeli hazır. Eğitilebilir parametre: "
      f"{sum(p.numel() for p in model.parameters() if p.requires_grad):,}")

criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(filter(lambda p: p.requires_grad, model.parameters()), lr=LR)
scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="max", patience=2, factor=0.5)


# ─── EĞİTİM / DEĞERLENDİRME ─────────────────────────────────────────────────
def run_epoch(loader, train: bool):
    model.train() if train else model.eval()
    total_loss, correct, total = 0, 0, 0
    torch.set_grad_enabled(train)
    desc = "Eğitim" if train else "Değerlendirme"
    for images, labels in tqdm(loader, desc=desc, leave=False):
        images, labels = images.to(DEVICE), labels.to(DEVICE)
        if train:
            optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        if train:
            loss.backward()
            optimizer.step()
        total_loss += loss.item()
        _, predicted = outputs.max(1)
        correct += predicted.eq(labels).sum().item()
        total += labels.size(0)
    torch.set_grad_enabled(True)
    return total_loss / len(loader), 100.0 * correct / total


history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}
best_val_acc = 0.0
gate_path = os.path.join(MODEL_DIR, "best_model_gate.pth")

print("\n" + "=" * 60 + "\nGATE EĞİTİMİ BAŞLIYOR\n" + "=" * 60)
start = time.time()

for epoch in range(1, EPOCHS + 1):
    tr_loss, tr_acc = run_epoch(train_loader, train=True)
    va_loss, va_acc = run_epoch(val_loader,   train=False)
    scheduler.step(va_acc)

    history["train_loss"].append(tr_loss)
    history["train_acc"].append(tr_acc)
    history["val_loss"].append(va_loss)
    history["val_acc"].append(va_acc)

    print(f"Epoch [{epoch:2d}/{EPOCHS}] "
          f"Train Loss: {tr_loss:.4f} Acc: {tr_acc:.2f}% | "
          f"Val Loss: {va_loss:.4f} Acc: {va_acc:.2f}%")

    if va_acc > best_val_acc:
        best_val_acc = va_acc
        torch.save(model.state_dict(), gate_path)
        print(f"  --> En iyi gate modeli kaydedildi ({best_val_acc:.2f}%)")

train_min = (time.time() - start) / 60


# ─── TEST ───────────────────────────────────────────────────────────────────
print("\n" + "=" * 60 + "\nTEST\n" + "=" * 60)
model.load_state_dict(torch.load(gate_path, map_location=DEVICE))
test_loss, test_acc = run_epoch(test_loader, train=False)
print(f"Test Loss: {test_loss:.4f} | Test Accuracy: {test_acc:.2f}%")

# Sınıf isimlerini ve sonuçları kaydet
with open(os.path.join(MODEL_DIR, "gate_class_names.json"), "w", encoding="utf-8") as f:
    json.dump(CLASS_NAMES, f, ensure_ascii=False, indent=2)

with open(os.path.join(MODEL_DIR, "results_gate.json"), "w", encoding="utf-8") as f:
    json.dump({
        "model": "efficientnet_b0_gate",
        "classes": CLASS_NAMES,
        "best_val_acc": best_val_acc,
        "test_acc": test_acc,
        "training_time_min": train_min,
        "num_positive": len(pos_paths),
        "num_negative": len(neg_paths),
    }, f, ensure_ascii=False, indent=2)

# Grafik
plt.figure(figsize=(12, 5))
plt.subplot(1, 2, 1)
plt.plot(history["train_loss"], label="Train"); plt.plot(history["val_loss"], label="Val")
plt.title("Gate Loss"); plt.legend()
plt.subplot(1, 2, 2)
plt.plot(history["train_acc"], label="Train"); plt.plot(history["val_acc"], label="Val")
plt.title("Gate Accuracy"); plt.legend()
plt.savefig(os.path.join(MODEL_DIR, "graph_gate.png"))

print(f"\n[süre] Eğitim süresi: {train_min:.2f} dk")
print(f"[sonuç] En iyi Val Acc: {best_val_acc:.2f}%  |  Test Acc: {test_acc:.2f}%")
print(f"[model] {gate_path}")
print("\nSonraki adım: modeli backend'e kopyala ->")
print(r"  copy models\best_model_gate.pth   backend\models\ ")
print(r"  copy models\gate_class_names.json backend\models\ ")
