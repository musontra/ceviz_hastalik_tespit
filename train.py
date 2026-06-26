import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms, models
from tqdm import tqdm
import matplotlib.pyplot as plt
import json
import time

# ─── AYARLAR ────────────────────────────────────────────────────────────────
DATA_DIR    = r"C:\bitirme_prj\data\train"
TEST_DIR    = r"C:\bitirme_prj\data\test"
MODEL_DIR   = r"C:\bitirme_prj\models"

IMG_SIZE    = 224
BATCH_SIZE  = 32
EPOCHS      = 25
LR          = 0.001
VAL_SPLIT   = 0.15

MODEL_NAME  = "efficientnet"   # 🔥 BURAYI DEĞİŞTİR: mobilenetv2 | resnet50 | efficientnet

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Kullanılan cihaz: {DEVICE}")

# ─── VERİ DÖNÜŞÜMÜ ──────────────────────────────────────────────────────────
train_transforms = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomVerticalFlip(),
    transforms.RandomRotation(20),
    transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.3),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225])
])

val_test_transforms = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225])
])

# ─── VERİ YÜKLEME ───────────────────────────────────────────────────────────
full_dataset = datasets.ImageFolder(DATA_DIR, transform=train_transforms)
class_names  = full_dataset.classes
num_classes  = len(class_names)

print(f"\nSınıflar ({num_classes} adet): {class_names}")

val_size   = int(len(full_dataset) * VAL_SPLIT)
train_size = len(full_dataset) - val_size
train_dataset, val_dataset = random_split(full_dataset, [train_size, val_size])

val_dataset.dataset = datasets.ImageFolder(DATA_DIR, transform=val_test_transforms)
test_dataset        = datasets.ImageFolder(TEST_DIR,  transform=val_test_transforms)

train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True,  num_workers=0, pin_memory=True)
val_loader   = DataLoader(val_dataset,   batch_size=BATCH_SIZE, shuffle=False, num_workers=0, pin_memory=True)
test_loader  = DataLoader(test_dataset,  batch_size=BATCH_SIZE, shuffle=False, num_workers=0, pin_memory=True)

print(f"\nEğitim: {train_size} | Doğrulama: {val_size} | Test: {len(test_dataset)}")

# ─── MODEL SEÇİCİ (FACTORY) ─────────────────────────────────────────────────
def get_model(model_name, num_classes):

    if model_name == "mobilenetv2":
        model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)
        for param in model.features.parameters():
            param.requires_grad = False

        model.classifier = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(model.last_channel, 256),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(256, num_classes)
        )

    elif model_name == "resnet50":
        model = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V1)
        for param in model.parameters():
            param.requires_grad = False

        model.fc = nn.Sequential(
            nn.Linear(model.fc.in_features, 256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes)
        )

    elif model_name == "efficientnet":
        model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
        for param in model.features.parameters():
            param.requires_grad = False

        model.classifier = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(model.classifier[1].in_features, 256),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(256, num_classes)
        )

    else:
        raise ValueError("Geçersiz model adı")

    return model

# ─── MODEL ──────────────────────────────────────────────────────────────────
model = get_model(MODEL_NAME, num_classes)
model = model.to(DEVICE)

print(f"\nModel: {MODEL_NAME}")
print(f"Toplam parametre: {sum(p.numel() for p in model.parameters()):,}")
print(f"Eğitilebilir parametre: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")

# ─── LOSS & OPTİMİZER ───────────────────────────────────────────────────────
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(filter(lambda p: p.requires_grad, model.parameters()), lr=LR)
scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='max', patience=3, factor=0.5)

# ─── EĞİTİM FONKSİYONLARI ───────────────────────────────────────────────────
def train_one_epoch(loader):
    model.train()
    total_loss, correct, total = 0, 0, 0

    for images, labels in tqdm(loader, desc="Eğitim", leave=False):
        images, labels = images.to(DEVICE), labels.to(DEVICE)

        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        total_loss += loss.item()
        _, predicted = outputs.max(1)
        correct += predicted.eq(labels).sum().item()
        total += labels.size(0)

    return total_loss / len(loader), 100. * correct / total


def evaluate(loader):
    model.eval()
    total_loss, correct, total = 0, 0, 0

    with torch.no_grad():
        for images, labels in tqdm(loader, desc="Değerlendirme", leave=False):
            images, labels = images.to(DEVICE), labels.to(DEVICE)

            outputs = model(images)
            loss = criterion(outputs, labels)

            total_loss += loss.item()
            _, predicted = outputs.max(1)
            correct += predicted.eq(labels).sum().item()
            total += labels.size(0)

    return total_loss / len(loader), 100. * correct / total

# ─── EĞİTİM DÖNGÜSÜ ─────────────────────────────────────────────────────────
history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}
best_val_acc = 0.0

print("\n" + "="*60)
print("EĞİTİM BAŞLIYOR")
print("="*60)

start_time = time.time()

for epoch in range(1, EPOCHS + 1):

    train_loss, train_acc = train_one_epoch(train_loader)
    val_loss, val_acc     = evaluate(val_loader)

    scheduler.step(val_acc)

    history["train_loss"].append(train_loss)
    history["train_acc"].append(train_acc)
    history["val_loss"].append(val_loss)
    history["val_acc"].append(val_acc)

    print(f"Epoch [{epoch:2d}/{EPOCHS}] "
          f"Train Loss: {train_loss:.4f} Acc: {train_acc:.2f}% | "
          f"Val Loss: {val_loss:.4f} Acc: {val_acc:.2f}%")

    if val_acc > best_val_acc:
        best_val_acc = val_acc
        torch.save(model.state_dict(), os.path.join(MODEL_DIR, f"best_model_{MODEL_NAME}.pth"))
        print(f"  --> En iyi model kaydedildi ({best_val_acc:.2f}%)")

end_time = time.time()
training_time = (end_time - start_time) / 60

# ─── TEST ───────────────────────────────────────────────────────────────────
print("\n" + "="*60)
print("TEST DEĞERLENDİRMESİ")
print("="*60)

model.load_state_dict(torch.load(os.path.join(MODEL_DIR, f"best_model_{MODEL_NAME}.pth")))

test_loss, test_acc = evaluate(test_loader)
print(f"Test Loss: {test_loss:.4f} | Test Accuracy: {test_acc:.2f}%")

# ─── SONUÇ KAYDI ────────────────────────────────────────────────────────────
results = {
    "model": MODEL_NAME,
    "best_val_acc": best_val_acc,
    "test_acc": test_acc,
    "training_time_min": training_time
}

with open(os.path.join(MODEL_DIR, f"results_{MODEL_NAME}.json"), "w") as f:
    json.dump(results, f, indent=2)

# ─── GRAFİK ─────────────────────────────────────────────────────────────────
plt.figure(figsize=(12,5))

plt.subplot(1,2,1)
plt.plot(history["train_loss"], label="Train")
plt.plot(history["val_loss"], label="Val")
plt.title("Loss")
plt.legend()

plt.subplot(1,2,2)
plt.plot(history["train_acc"], label="Train")
plt.plot(history["val_acc"], label="Val")
plt.title("Accuracy")
plt.legend()

plt.savefig(os.path.join(MODEL_DIR, f"graph_{MODEL_NAME}.png"))
plt.show()

print(f"\n⏱ Eğitim süresi: {training_time:.2f} dakika")
print(f"📊 En iyi Val Acc: {best_val_acc:.2f}%")
print(f"🧪 Test Acc: {test_acc:.2f}%")