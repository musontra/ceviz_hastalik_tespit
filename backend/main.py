"""Bitki yaprağı hastalık tespiti API'si (iki aşamalı).

Aşama 1 — gate: görüntü desteklenen 12 bitkiden birinin yaprağı mı? (EfficientNet-B0, 2 sınıf)
Aşama 2 — 52 sınıflı EfficientNet-B0 (models/v4, seed 42): sınıf + bitki.
Hastalık bilgisi: disease_info.json (kaynaklı; doğrulanmamış sınıflar açıkça işaretli).
Yanıt alanları eski sürümle geri uyumludur; yeni alanlar: plant, plant_confidence, gate_confidence,
is_supported_leaf, top5, is_healthy, info_verified, sources.
"""
import io
import json
import os
from typing import Dict, List, Optional

import torch
import torch.nn as nn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from pydantic import BaseModel
from torchvision import models, transforms

# ─── AYARLAR ────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "efficientnet_52_v4.pth")
CLASS_NAMES_PATH = os.path.join(MODEL_DIR, "class_names_52.json")
PLANT_MAP_PATH = os.path.join(MODEL_DIR, "plant_map.json")
# Varsayılan: eski 12 bitkilik gate. gate_v2 ceviz çeşidi setinde kabulü düşürdüğü için Faz 2 kuralıyla seçilmedi
# (analysis/faz3/faz2_gate.md); GATE_FILE=gate_v2.pth ile değiştirilebilir.
GATE_FILE = os.environ.get("GATE_FILE", "gate_12_v4.pth")
GATE_MODEL_PATH = os.path.join(MODEL_DIR, GATE_FILE)
GATE_CLASS_NAMES_PATH = os.path.join(MODEL_DIR, "gate_class_names_v2.json")
DISEASE_INFO_PATH = os.path.join(BASE_DIR, "disease_info.json")

IMG_SIZE = 224
TOP_K = 5
GATE_THRESHOLD = 50.0   # p(plant_leaf) %; argmax eşiği (analysis/faz3/KARARLAR.md K20)
PLANT_WARN_THRESHOLD = 0.70   # bitki uyumsuzluğu uyarısı; v4 val'den (analysis/faz6/faz6_bitki_uyari.md, t = 0,7008)
# Windows'ta CUDA_VISIBLE_DEVICES="" iken is_available() True, device_count() 0 dönebiliyor; ikisi de kontrol edilir.
DEVICE = torch.device("cuda" if torch.cuda.is_available() and torch.cuda.device_count() > 0 else "cpu")


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_model(model_path: str, num_classes: int) -> nn.Module:
    """EfficientNet-B0 + eğitimdeki başlık (Dropout 0.3 - Linear 256 - ReLU - Dropout 0.2 - Linear N)."""
    model = models.efficientnet_b0(weights=None)
    model.classifier = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(model.classifier[1].in_features, 256),
        nn.ReLU(),
        nn.Dropout(0.2),
        nn.Linear(256, num_classes),
    )
    model.load_state_dict(torch.load(model_path, map_location="cpu", weights_only=True))
    model.to(DEVICE)
    model.eval()
    return model


CLASS_NAMES: List[str] = load_json(CLASS_NAMES_PATH)
PLANT_MAP: Dict[str, dict] = load_json(PLANT_MAP_PATH)
DISEASE_INFO: Dict[str, dict] = load_json(DISEASE_INFO_PATH)["siniflar"]
PLANT_TR: Dict[str, str] = {v["bitki"]: v["bitki_tr"] for v in PLANT_MAP.values()}
SUPPORTED_PLANTS = sorted(set(PLANT_TR.values()))
# Bitki seçimi: anahtar = plant_map "bitki" (ör. "Walnut"); Türkçe ad ("ceviz") da kabul edilir, büyük/küçük harf duyarsız.
PLANT_CLASSES: Dict[str, List[int]] = {p: [i for i, c in enumerate(CLASS_NAMES) if PLANT_MAP[c]["bitki"] == p]
                                       for p in sorted(PLANT_TR)}
PLANT_ALIASES: Dict[str, str] = {**{p.casefold(): p for p in PLANT_TR}, **{tr.casefold(): p for p, tr in PLANT_TR.items()}}
VALID_PLANTS = [{"key": p, "name": PLANT_TR[p], "classes": len(PLANT_CLASSES[p])} for p in sorted(PLANT_TR)]


def resolve_plant(name: Optional[str]) -> Optional[str]:
    """Boş/None → None; geçerli ad → plant_map anahtarı; geçersiz → HTTP 400 (geçerli liste ile)."""
    if name is None or not name.strip():
        return None
    key = PLANT_ALIASES.get(name.strip().casefold())
    if key is None:
        raise HTTPException(status_code=400, detail={"message": f"Geçersiz bitki adı: {name}", "valid_plants": VALID_PLANTS})
    return key


def class_probs(logits: torch.Tensor, plant: Optional[str] = None) -> torch.Tensor:
    """Softmax; bitki verilirse yalnız o bitkinin sınıfları (diğer logitler -inf) üzerinde yeniden softmax."""
    if plant is not None:
        mask = torch.full_like(logits, float("-inf"))
        mask[PLANT_CLASSES[plant]] = 0.0
        logits = logits + mask
    return torch.softmax(logits, dim=0)

print(f"52 sınıflı model yükleniyor: {MODEL_PATH}")
model = load_model(MODEL_PATH, len(CLASS_NAMES))

GATE_CLASS_NAMES: List[str] = []
gate_model = None
if os.path.exists(GATE_MODEL_PATH):
    GATE_CLASS_NAMES = load_json(GATE_CLASS_NAMES_PATH)
    print(f"Gate modeli yükleniyor: {GATE_MODEL_PATH}")
    gate_model = load_model(GATE_MODEL_PATH, len(GATE_CLASS_NAMES))
else:
    print(f"UYARI: gate modeli bulunamadı ({GATE_MODEL_PATH}); 1. aşama devre dışı.")
print(f"Modeller yüklendi. Cihaz: {DEVICE}")

transform = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

# ─── FASTAPI ─────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Bitki Yaprağı Hastalık Tespiti API",
    description="12 bitki / 52 sınıf; iki aşamalı (gate + sınıflandırıcı). Sonuçlar ön sonuçtur, kesin teşhis değildir.",
    version="2.0.0",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class Prediction(BaseModel):
    key: str
    name: str
    plant: str
    confidence: float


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
    plant: str
    plant_confidence: float
    gate_confidence: float
    is_supported_leaf: bool
    top5: List[Prediction]
    is_healthy: bool
    info_verified: bool
    sources: list
    is_walnut_leaf: bool   # eski sürümle geri uyum (= plant == ceviz)
    plant_filter: Optional[str] = None   # istekte bitki seçildiyse plant_map anahtarı
    plant_warning: bool = False          # seçilen bitkinin maskesiz toplam olasılığı < PLANT_WARN_THRESHOLD


def class_info(key: str) -> dict:
    info = DISEASE_INFO.get(key)
    if info is None:
        return {"tr_name": key, "description": "Bilgi henüz doğrulanmadı.", "symptoms": [], "treatment": [],
                "severity": "Doğrulanmadı", "kaynaklar": [], "dogrulama": "doğrulanmadı"}
    return info


def run_gate(x: torch.Tensor) -> float:
    """p(plant_leaf) yüzdesi; gate yoksa 100."""
    if gate_model is None:
        return 100.0
    with torch.no_grad():
        probs = torch.softmax(gate_model(x), dim=1)[0]
    return round(probs[GATE_CLASS_NAMES.index("plant_leaf")].item() * 100, 2)


def plant_warning(logits: torch.Tensor, plant: Optional[str]) -> bool:
    """Bitki seçildiyse: maskesiz softmax'ta seçilen bitkinin sınıflarının toplam olasılığı eşiğin altında mı?"""
    if plant is None:
        return False
    return bool(torch.softmax(logits, dim=0)[PLANT_CLASSES[plant]].sum().item() < PLANT_WARN_THRESHOLD)


def build_response(probs: torch.Tensor, gate_conf: float, plant_filter: Optional[str] = None,
                   warn: bool = False) -> PredictionResponse:
    idx = int(probs.argmax())
    key = CLASS_NAMES[idx]
    plant = PLANT_MAP[key]["bitki"]
    plant_conf = sum(probs[i].item() for i, c in enumerate(CLASS_NAMES) if PLANT_MAP[c]["bitki"] == plant)
    info = class_info(key)
    top = torch.topk(probs, k=min(TOP_K, len(CLASS_NAMES)))
    top5 = [Prediction(key=CLASS_NAMES[i], name=class_info(CLASS_NAMES[i])["tr_name"],
                       plant=PLANT_TR[PLANT_MAP[CLASS_NAMES[i]]["bitki"]], confidence=round(p * 100, 2))
            for p, i in zip(top.values.tolist(), top.indices.tolist())]
    return PredictionResponse(
        success=True, disease_key=key, disease_name=info["tr_name"], confidence=round(probs[idx].item() * 100, 2),
        description=info["description"], symptoms=info["symptoms"], treatment=info["treatment"], severity=info["severity"],
        all_predictions={c: round(probs[i].item() * 100, 2) for i, c in enumerate(CLASS_NAMES)},
        plant=PLANT_TR[plant], plant_confidence=round(plant_conf * 100, 2), gate_confidence=gate_conf,
        is_supported_leaf=True, top5=top5, is_healthy=bool(PLANT_MAP[key]["saglikli_sinif"]),
        info_verified=info.get("dogrulama", "").startswith("kaynaklı"), sources=info.get("kaynaklar", []),
        is_walnut_leaf=plant == "Walnut", plant_filter=plant_filter, plant_warning=warn,
    )


@app.get("/")
def root():
    return {"message": "Bitki Yaprağı Hastalık Tespiti API", "version": "2.0.0", "status": "active", "device": str(DEVICE)}


@app.get("/health")
def health():
    return {"status": "healthy", "model": "EfficientNet-B0 (52 sınıf, models/v4 seed 42)", "classes": len(CLASS_NAMES),
            "plants": SUPPORTED_PLANTS, "gate_enabled": gate_model is not None, "gate_file": GATE_FILE,
            "gate_threshold": GATE_THRESHOLD}


@app.get("/plants")
def plants():
    return {"plants": VALID_PLANTS}


@app.post("/predict", response_model=PredictionResponse)
async def predict(file: UploadFile = File(...), plant: Optional[str] = Form(None)):
    plant_key = resolve_plant(plant)
    ct = file.content_type or ""
    if ct and ct != "application/octet-stream" and not ct.startswith("image/"):
        raise HTTPException(status_code=400, detail="Lütfen bir görüntü dosyası gönderin.")
    try:
        image = Image.open(io.BytesIO(await file.read())).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="Görüntü okunamadı.")
    try:
        x = transform(image).unsqueeze(0).to(DEVICE)
        gate_conf = run_gate(x)
        if gate_conf < GATE_THRESHOLD:
            raise HTTPException(status_code=422, detail={
                "message": "Görüntüde desteklenen bir bitki yaprağı tespit edilemedi. Lütfen desteklenen bitkilerden "
                           "birinin yaprağını net biçimde çekin.",
                "gate_confidence": gate_conf, "is_supported_leaf": False, "supported_plants": SUPPORTED_PLANTS})
        with torch.no_grad():
            logits = model(x)[0]
        return build_response(class_probs(logits, plant_key), gate_conf, plant_key, plant_warning(logits, plant_key))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tahmin hatası: {e}")
