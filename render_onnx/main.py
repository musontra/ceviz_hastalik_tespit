"""ONNX Runtime ile aynı API (torch içe aktarılmaz; düşük bellek seçeneği).

Çalıştırma (Render): uvicorn main:app --host 0.0.0.0 --port $PORT  — backend/main_onnx.py kopyası
Modeller: models/efficientnet_52_v4.onnx, models/<GATE_FILE> (varsayılan gate_12_v4.onnx).
Ön işleme main.py ile aynı: Resize((224,224)) bilineer + ImageNet normalize. Yanıt şeması main.py ile aynıdır.
"""
import io
import json
import os
from typing import Dict, List, Optional

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from pydantic import BaseModel

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "efficientnet_52_v4.onnx")
GATE_FILE = os.environ.get("GATE_FILE", "gate_12_v4.onnx")
GATE_MODEL_PATH = os.path.join(MODEL_DIR, GATE_FILE)
IMG_SIZE, TOP_K, GATE_THRESHOLD = 224, 5, 50.0
PLANT_WARN_THRESHOLD = 0.70   # bitki uyumsuzluğu uyarısı; v4 val'den (analysis/faz6/faz6_bitki_uyari.md, t = 0,7008)
MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


CLASS_NAMES: List[str] = load_json(os.path.join(MODEL_DIR, "class_names_52.json"))
PLANT_MAP: Dict[str, dict] = load_json(os.path.join(MODEL_DIR, "plant_map.json"))
DISEASE_INFO: Dict[str, dict] = load_json(os.path.join(BASE_DIR, "disease_info.json"))["siniflar"]
GATE_CLASS_NAMES: List[str] = load_json(os.path.join(MODEL_DIR, "gate_class_names_v2.json"))
PLANT_TR: Dict[str, str] = {v["bitki"]: v["bitki_tr"] for v in PLANT_MAP.values()}
SUPPORTED_PLANTS = sorted(set(PLANT_TR.values()))
# Bitki seçimi (main.py ile aynı kurallar)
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

session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])
gate_session = (ort.InferenceSession(GATE_MODEL_PATH, providers=["CPUExecutionProvider"])
                if os.path.exists(GATE_MODEL_PATH) else None)
if gate_session is None:
    print(f"UYARI: gate modeli bulunamadı ({GATE_MODEL_PATH}); 1. aşama devre dışı.")

app = FastAPI(title="Bitki Yaprağı Hastalık Tespiti API (ONNX)", version="2.0.0-onnx",
              description="main.py ile aynı API; ONNX Runtime CPU. Sonuçlar ön sonuçtur, kesin teşhis değildir.")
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
    is_walnut_leaf: bool
    plant_filter: Optional[str] = None
    plant_warning: bool = False


def preprocess(image: Image.Image) -> np.ndarray:
    a = np.asarray(image.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.BILINEAR), dtype=np.float32) / 255.0
    return ((a - MEAN) / STD).transpose(2, 0, 1)[None].astype(np.float32)


def softmax(z: np.ndarray) -> np.ndarray:
    e = np.exp(z - z.max())
    return e / e.sum()


def class_probs(logits: np.ndarray, plant: Optional[str] = None) -> np.ndarray:
    """Softmax; bitki verilirse yalnız o bitkinin sınıfları üzerinde yeniden softmax (diğerleri 0)."""
    if plant is None:
        return softmax(logits)
    out = np.zeros_like(logits)
    idx = PLANT_CLASSES[plant]
    out[idx] = softmax(logits[idx])
    return out


def class_info(key: str) -> dict:
    return DISEASE_INFO.get(key, {"tr_name": key, "description": "Bilgi henüz doğrulanmadı.", "symptoms": [], "treatment": [],
                                  "severity": "Doğrulanmadı", "kaynaklar": [], "dogrulama": "doğrulanmadı"})


def run_gate(x: np.ndarray) -> float:
    if gate_session is None:
        return 100.0
    p = softmax(gate_session.run(None, {"input": x})[0][0])
    return round(float(p[GATE_CLASS_NAMES.index("plant_leaf")]) * 100, 2)


def plant_warning(logits: np.ndarray, plant: Optional[str]) -> bool:
    """Bitki seçildiyse: maskesiz softmax'ta seçilen bitkinin sınıflarının toplam olasılığı eşiğin altında mı?"""
    if plant is None:
        return False
    return bool(softmax(logits)[PLANT_CLASSES[plant]].sum() < PLANT_WARN_THRESHOLD)


def build_response(probs: np.ndarray, gate_conf: float, plant_filter: Optional[str] = None,
                   warn: bool = False) -> PredictionResponse:
    idx = int(probs.argmax())
    key = CLASS_NAMES[idx]
    plant = PLANT_MAP[key]["bitki"]
    plant_conf = float(sum(probs[i] for i, c in enumerate(CLASS_NAMES) if PLANT_MAP[c]["bitki"] == plant))
    info = class_info(key)
    top = np.argsort(-probs)[:TOP_K]
    top5 = [Prediction(key=CLASS_NAMES[i], name=class_info(CLASS_NAMES[i])["tr_name"],
                       plant=PLANT_TR[PLANT_MAP[CLASS_NAMES[i]]["bitki"]], confidence=round(float(probs[i]) * 100, 2))
            for i in top]
    return PredictionResponse(
        success=True, disease_key=key, disease_name=info["tr_name"], confidence=round(float(probs[idx]) * 100, 2),
        description=info["description"], symptoms=info["symptoms"], treatment=info["treatment"], severity=info["severity"],
        all_predictions={c: round(float(probs[i]) * 100, 2) for i, c in enumerate(CLASS_NAMES)},
        plant=PLANT_TR[plant], plant_confidence=round(plant_conf * 100, 2), gate_confidence=gate_conf,
        is_supported_leaf=True, top5=top5, is_healthy=bool(PLANT_MAP[key]["saglikli_sinif"]),
        info_verified=info.get("dogrulama", "").startswith("kaynaklı"), sources=info.get("kaynaklar", []),
        is_walnut_leaf=plant == "Walnut", plant_filter=plant_filter, plant_warning=warn,
    )


@app.get("/")
def root():
    return {"message": "Bitki Yaprağı Hastalık Tespiti API (ONNX)", "version": "2.0.0-onnx", "status": "active", "device": "cpu"}


@app.get("/health")
def health():
    return {"status": "healthy", "model": "EfficientNet-B0 (52 sınıf, models/v4 seed 42) — ONNX Runtime",
            "classes": len(CLASS_NAMES), "plants": SUPPORTED_PLANTS, "gate_enabled": gate_session is not None,
            "gate_file": GATE_FILE, "gate_threshold": GATE_THRESHOLD}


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
        x = preprocess(Image.open(io.BytesIO(await file.read())))
    except Exception:
        raise HTTPException(status_code=400, detail="Görüntü okunamadı.")
    try:
        gate_conf = run_gate(x)
        if gate_conf < GATE_THRESHOLD:
            raise HTTPException(status_code=422, detail={
                "message": "Görüntüde desteklenen bir bitki yaprağı tespit edilemedi. Lütfen desteklenen bitkilerden "
                           "birinin yaprağını net biçimde çekin.",
                "gate_confidence": gate_conf, "is_supported_leaf": False, "supported_plants": SUPPORTED_PLANTS})
        logits = session.run(None, {"input": x})[0][0]
        return build_response(class_probs(logits, plant_key), gate_conf, plant_key, plant_warning(logits, plant_key))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tahmin hatası: {e}")
