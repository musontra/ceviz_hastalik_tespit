"""
test_pipeline.py
────────────────
2 aşamalı sistemi (gate + hastalık) sunucu açmadan doğrular.

Test eder:
  1) Gerçek ceviz yaprakları (data/test/*)  -> gate GEÇMELİ, hastalık tahmini yapılmalı
  2) Negatif örnekler (data/negative/*)     -> gate REDDETMELİ
  3) Sentetik koyu/kahverengi dokular       -> gate REDDETMELİ (asıl hata senaryosu)

Kullanım:
    python test_pipeline.py
"""

import os
import json
import random

import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")
IMG_SIZE  = 224
DEVICE    = torch.device("cuda" if torch.cuda.is_available() else "cpu")
GATE_THRESHOLD = 60.0

transform = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


def build(num_classes):
    m = models.efficientnet_b0(weights=None)
    m.classifier = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(m.classifier[1].in_features, 256),
        nn.ReLU(),
        nn.Dropout(0.2),
        nn.Linear(256, num_classes),
    )
    return m


# Modelleri yükle
with open(os.path.join(MODEL_DIR, "class_names.json"), encoding="utf-8") as f:
    DISEASE_CLASSES = json.load(f)
with open(os.path.join(MODEL_DIR, "gate_class_names.json"), encoding="utf-8") as f:
    GATE_CLASSES = json.load(f)

disease_model = build(len(DISEASE_CLASSES))
disease_model.load_state_dict(torch.load(os.path.join(MODEL_DIR, "best_model_efficientnet.pth"),
                                         map_location=DEVICE, weights_only=True))
disease_model.to(DEVICE).eval()

gate_model = build(len(GATE_CLASSES))
gate_model.load_state_dict(torch.load(os.path.join(MODEL_DIR, "best_model_gate.pth"),
                                      map_location=DEVICE, weights_only=True))
gate_model.to(DEVICE).eval()

WALNUT_IDX = GATE_CLASSES.index("walnut_leaf")


def predict(path):
    img = Image.open(path).convert("RGB")
    x = transform(img).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        gate_p = torch.softmax(gate_model(x), dim=1)[0]
    gate_conf = gate_p[WALNUT_IDX].item() * 100
    if gate_conf < GATE_THRESHOLD:
        return False, gate_conf, None, 0.0
    with torch.no_grad():
        dis_p = torch.softmax(disease_model(x), dim=1)[0]
    conf, idx = dis_p.max(0)
    return True, gate_conf, DISEASE_CLASSES[idx.item()], conf.item() * 100


def sample_files(root, n):
    files = []
    for dp, _, fs in os.walk(root):
        for fn in fs:
            if fn.lower().endswith((".jpg", ".jpeg", ".png")):
                files.append(os.path.join(dp, fn))
    random.shuffle(files)
    return files[:n]


def run_group(title, files, expect_walnut):
    print(f"\n=== {title} (beklenen: {'GEÇ' if expect_walnut else 'REDDET'}) ===")
    ok = 0
    for p in files:
        is_w, gconf, dclass, dconf = predict(p)
        correct = (is_w == expect_walnut)
        ok += correct
        mark = "[OK]" if correct else "[X] "
        if is_w:
            print(f"  {mark} GECTI  (ceviz %{gconf:5.1f}) -> {dclass} %{dconf:5.1f}  | {os.path.basename(p)}")
        else:
            print(f"  {mark} RED    (ceviz %{gconf:5.1f})  | {os.path.basename(p)}")
    print(f"  doğru: {ok}/{len(files)}  (%{100*ok/max(len(files),1):.1f})")
    return ok, len(files)


if __name__ == "__main__":
    random.seed(0)
    total_ok = total = 0

    for cls in DISEASE_CLASSES:
        o, t = run_group(f"Ceviz: {cls}", sample_files(os.path.join(BASE_DIR, "data", "test", cls), 5), True)
        total_ok += o; total += t

    for src in ("imagenette", "flowers", "imagewoof", "synthetic_dark"):
        d = os.path.join(BASE_DIR, "data", "negative", src)
        if os.path.isdir(d):
            o, t = run_group(f"Negatif: {src}", sample_files(d, 5), False)
            total_ok += o; total += t

    print(f"\n{'='*50}\nGENEL DOĞRULUK: {total_ok}/{total}  (%{100*total_ok/max(total,1):.1f})")
