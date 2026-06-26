import os
import json
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import io

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict

# ─── AYARLAR ────────────────────────────────────────────────────────────────
BASE_DIR         = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH       = os.path.join(BASE_DIR, "models", "best_model_efficientnet.pth")
CLASS_NAMES_PATH = os.path.join(BASE_DIR, "models", "class_names.json")

# AŞAMA-1: GATE modeli (ceviz yaprağı mı, değil mi?)
GATE_MODEL_PATH       = os.path.join(BASE_DIR, "models", "best_model_gate.pth")
GATE_CLASS_NAMES_PATH = os.path.join(BASE_DIR, "models", "gate_class_names.json")

IMG_SIZE         = 224
DEVICE           = torch.device("cuda" if torch.cuda.is_available() else "cpu")
CONFIDENCE_THRESHOLD = 70.0  # hastalık modeli: %70 altı düşük güven uyarısı

# Gate eşiği: "walnut_leaf" olasılığı bu değerin altındaysa görüntü reddedilir
GATE_THRESHOLD       = 60.0  # %

# ─── HASTALIK BİLGİLERİ ─────────────────────────────────────────────────────
DISEASE_INFO: Dict[str, dict] = {
    "Walnut_Anthracnose": {
        "tr_name": "Ceviz Antraknoz Hastalığı",
        "description": "Gnomonia leptostyla mantarının neden olduğu fungal bir hastalıktır. Yapraklarda kahverengi-siyah lekeler ve erken yaprak dökülmesine yol açar.",
        "symptoms": [
            "Yapraklarda kahverengi-siyah düzensiz lekeler",
            "Yaprak kenarlarından başlayan kuruma",
            "Erken yaprak dökülmesi",
            "Meyvelerde siyah lekeler ve çürüme"
        ],
        "treatment": [
            "Bakır içerikli fungisitler uygulayın (örn. Bordo bulamacı)",
            "Hasta yaprakları toplayıp imha edin",
            "Ağaç çevresini temiz tutun",
            "İlkbaharda tomurcuk patlaması öncesi koruyucu ilaçlama yapın"
        ],
        "severity": "Orta-Yüksek"
    },
    "Walnut_Blotch": {
        "tr_name": "Ceviz Yaprak Leke Hastalığı",
        "description": "Ophiognomonia leptostyla'nın neden olduğu fungal bir hastalıktır. Yapraklarda büyük kahverengi lekeler oluşturur.",
        "symptoms": [
            "Yapraklarda büyük, düzensiz kahverengi lekeler",
            "Leke kenarlarında sarı hale",
            "Yaprak yüzeyinde siyah sporlar",
            "Şiddetli enfeksiyonda yaprak dökülmesi"
        ],
        "treatment": [
            "Mankozeb veya klorotalonil içerikli fungisit uygulayın",
            "Hasta bitki artıklarını imha edin",
            "Ağaçlar arası mesafeyi artırarak hava sirkülasyonu sağlayın",
            "Yağmurlu dönemlerde koruyucu ilaçlama yapın"
        ],
        "severity": "Orta"
    },
    "Walnut_Gall_Mite": {
        "tr_name": "Ceviz Parmakçık Akarı",
        "description": "Aceria erinea akarının neden olduğu bir hastalıktır. Yapraklarda karakteristik tüylü galler (ur) oluşturur.",
        "symptoms": [
            "Yaprak üst yüzeyinde kabarık yeşil-sarı lekeler",
            "Yaprak alt yüzeyinde beyaz-kahverengi tüylü ur oluşumu",
            "Yapraklarda şekil bozukluğu",
            "Şiddetli enfeksiyonda yaprak dökülmesi"
        ],
        "treatment": [
            "Kükürt içerikli akarisit uygulayın",
            "İlkbaharda tomurcuk patlaması öncesi ilaçlama yapın",
            "Hasta yaprakları toplayıp imha edin",
            "Doğal düşmanların (yırtıcı akarlar) korunmasına dikkat edin"
        ],
        "severity": "Düşük-Orta"
    },
    "Walnut_Normal": {
        "tr_name": "Sağlıklı Ceviz Yaprağı",
        "description": "Yaprak sağlıklı görünmektedir, herhangi bir hastalık belirtisi tespit edilmemiştir.",
        "symptoms": [],
        "treatment": [
            "Düzenli sulama yapın",
            "Dengeli gübre uygulayın",
            "Periyodik kontroller ile erken tespit sağlayın",
            "Ağaç çevresini temiz tutun"
        ],
        "severity": "Yok"
    },
    "Walnut_Shot_hole": {
        "tr_name": "Ceviz Kurşun Deliği Hastalığı",
        "description": "Wilsonomyces carpophilus mantarının neden olduğu fungal bir hastalıktır. Yapraklarda delikler oluşturması ile karakteristiktir.",
        "symptoms": [
            "Yapraklarda küçük kahverengi lekeler",
            "Lekelerin ortasının dökülerek delik oluşturması",
            "Yapraklarda çok sayıda küçük delik görünümü",
            "Erken yaprak dökülmesi"
        ],
        "treatment": [
            "Bakır oksiklorür içerikli fungisit uygulayın",
            "İlkbaharda tomurcuk patlaması döneminde ilaçlama yapın",
            "Hasta yaprakları toplayıp yakın",
            "Ağaçların havalanmasını artırın, aşırı sulama yapmayın"
        ],
        "severity": "Orta"
    }
}

# ─── MODEL YÜKLEME ───────────────────────────────────────────────────────────
def load_model(model_path: str, num_classes: int):
    """EfficientNet-B0 (hem gate hem hastalık modeli aynı mimaride)."""
    model = models.efficientnet_b0(weights=None)
    model.classifier = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(model.classifier[1].in_features, 256),
        nn.ReLU(),
        nn.Dropout(0.2),
        nn.Linear(256, num_classes)
    )
    model.load_state_dict(torch.load(model_path, map_location=DEVICE, weights_only=True))
    model.to(DEVICE)
    model.eval()
    return model

# Hastalık sınıf isimlerini yükle
with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as f:
    CLASS_NAMES = json.load(f)

# AŞAMA-2: Hastalık modelini yükle
print(f"Hastalık modeli yükleniyor: {MODEL_PATH}")
model = load_model(MODEL_PATH, len(CLASS_NAMES))
print(f"Hastalık modeli yüklendi. Cihaz: {DEVICE}")

# AŞAMA-1: Gate modelini yükle (varsa). Yoksa uygulama yine çalışır ama
# 2 aşamalı filtre devre dışı kalır.
GATE_CLASS_NAMES: list = []
gate_model = None
if os.path.exists(GATE_MODEL_PATH) and os.path.exists(GATE_CLASS_NAMES_PATH):
    with open(GATE_CLASS_NAMES_PATH, "r", encoding="utf-8") as f:
        GATE_CLASS_NAMES = json.load(f)
    print(f"Gate modeli yükleniyor: {GATE_MODEL_PATH}")
    gate_model = load_model(GATE_MODEL_PATH, len(GATE_CLASS_NAMES))
    print(f"Gate modeli yüklendi. Sınıflar: {GATE_CLASS_NAMES}")
else:
    print("⚠ Gate modeli bulunamadı — 2 aşamalı filtre DEVRE DIŞI. "
          "Önce train_gate.py ile eğitip backend/models/ altına kopyalayın.")

# ─── GÖRÜNTÜ DÖNÜŞÜMÜ ───────────────────────────────────────────────────────
transform = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225])
])

# ─── FASTAPI UYGULAMASI ──────────────────────────────────────────────────────
app = FastAPI(
    title="Ceviz Hastalık Tespiti API",
    description="Ceviz yaprağı görüntüsünden hastalık tespit eden yapay zeka API'si",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── RESPONSE MODELİ ─────────────────────────────────────────────────────────
class PredictionResponse(BaseModel):
    success: bool
    disease_key: str
    disease_name: str
    confidence: float
    description: str
    symptoms: list
    treatment: list
    severity: str
    all_predictions: dict
    is_walnut_leaf: bool = True          # Aşama-1 sonucu
    gate_confidence: float = 0.0         # "ceviz yaprağı" olma olasılığı (%)

# ─── ENDPOİNTLER ─────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {
        "message": "Ceviz Hastalık Tespiti API",
        "version": "1.0.0",
        "status": "active",
        "device": str(DEVICE)
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model": "EfficientNet-B0",
        "classes": CLASS_NAMES,
        "gate_enabled": gate_model is not None,
        "gate_classes": GATE_CLASS_NAMES,
        "gate_threshold": GATE_THRESHOLD,
    }

@app.post("/predict", response_model=PredictionResponse)
async def predict(file: UploadFile = File(...)):
    ct = file.content_type or ""
    if ct and ct not in ("application/octet-stream",) and not ct.startswith("image/"):
        raise HTTPException(status_code=400, detail="Lütfen bir görüntü dosyası gönderin.")

    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        input_tensor = transform(image).unsqueeze(0).to(DEVICE)

        # ── AŞAMA-1: GATE — bu bir ceviz yaprağı mı? ──────────────────────
        gate_confidence_val = 100.0
        if gate_model is not None:
            with torch.no_grad():
                gate_out   = gate_model(input_tensor)
                gate_probs = torch.softmax(gate_out, dim=1)[0]

            walnut_idx = GATE_CLASS_NAMES.index("walnut_leaf")
            gate_confidence_val = round(gate_probs[walnut_idx].item() * 100, 2)

            # "ceviz yaprağı" olasılığı eşiğin altındaysa hastalık modelini
            # hiç çalıştırmadan reddet
            if gate_confidence_val < GATE_THRESHOLD:
                raise HTTPException(
                    status_code=422,
                    detail=(
                        "Görüntüde ceviz yaprağı tespit edilemedi "
                        f"(ceviz yaprağı olasılığı: %{gate_confidence_val}). "
                        "Lütfen net bir ceviz yaprağı fotoğrafı çekin."
                    )
                )

        # ── AŞAMA-2: Hastalık sınıflandırması ─────────────────────────────
        with torch.no_grad():
            outputs = model(input_tensor)
            probabilities = torch.softmax(outputs, dim=1)[0]

        confidence, predicted_idx = probabilities.max(0)
        predicted_class = CLASS_NAMES[predicted_idx.item()]
        confidence_val = round(confidence.item() * 100, 2)

        all_preds = {
            CLASS_NAMES[i]: round(probabilities[i].item() * 100, 2)
            for i in range(len(CLASS_NAMES))
        }

        info = DISEASE_INFO.get(predicted_class, {
            "tr_name": predicted_class,
            "description": "Bilgi bulunamadı.",
            "symptoms": [],
            "treatment": [],
            "severity": "Bilinmiyor"
        })

        return PredictionResponse(
            success=True,
            disease_key=predicted_class,
            disease_name=info["tr_name"],
            confidence=confidence_val,
            description=info["description"],
            symptoms=info["symptoms"],
            treatment=info["treatment"],
            severity=info["severity"],
            all_predictions=all_preds,
            is_walnut_leaf=True,
            gate_confidence=gate_confidence_val
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tahmin hatası: {str(e)}")