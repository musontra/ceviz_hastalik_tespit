"""Görüntü uygunluğuna duyarlı iki aşamalı güvenilir tespit — kalite ve belirsizlik kararları.

Yalnız numpy + PIL (torch/scipy yok): hem main.py (PyTorch) hem main_onnx.py (ONNX) kullanır.
Eşikler models/guvenilirlik.json dosyasından okunur; hepsi v4 val üzerinde seçilmiştir
(analysis/faz10/b_guvenilir.json, analysis/faz10/d_esikler.json). Test verisinde değiştirilmez.

Karar sırası (analysis/faz10 ölçümleriyle aynı):
  1) gate: p(plant_leaf) < gate eşiği           → 422, reason="unsupported"
  2) kalite: bulanık / karanlık / aşırı parlak  → 422, reason="quality" (yeniden çek)
  3) belirsizlik: en yüksek olasılık < eşik     → 200, status="retake", reason="uncertain"
  4) aksi halde                                  → 200, status="ok"
"""
from __future__ import annotations

import json
from typing import Optional

import numpy as np
from PIL import Image

IMG_SIZE = 224
GRAY = np.array([0.299, 0.587, 0.114], np.float32)
MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)
PREPROCESSING = ("RGB'ye çevir → Resize(224×224, bilineer, en/boy korunmaz) → /255 → "
                 "ImageNet ortalama/std normalize; kalite ölçüsü aynı 224×224 görüntüde")

RETAKE_MESSAGES = {
    "blur": "Fotoğraf bulanık görünüyor. Telefonu sabit tutup yaprağa odaklanarak yeniden çekin.",
    "dark": "Fotoğraf çok karanlık. Daha aydınlık bir ortamda yeniden çekin.",
    "bright": "Fotoğraf aşırı parlak. Doğrudan güneş ışığından kaçınarak yeniden çekin.",
    "uncertain": "Model bu fotoğraftan emin bir sonuç çıkaramadı. Yaprağı yakından, net ve tek başına "
                 "çekerek yeniden deneyin; gerekirse bitkiyi seçin.",
}
DISCLAIMER = ("Bu sonuç bir ön değerlendirmedir, kesin tanı değildir. Kesin tanı ve ilaçlama kararı için "
              "ziraat mühendisine veya il/ilçe tarım müdürlüğüne danışın.")


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    for k in ("gate", "kalite", "guven"):
        if k not in cfg:
            raise ValueError(f"guvenilirlik.json: '{k}' alanı eksik")
    return cfg


def resize224(image: Image.Image) -> np.ndarray:
    """Modelin gördüğü görüntü: RGB, 224×224 bilineer, uint8."""
    return np.asarray(image.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.BILINEAR), dtype=np.uint8)


def normalize(img224: np.ndarray) -> np.ndarray:
    """uint8 (224,224,3) → float32 (1,3,224,224), ImageNet normalize."""
    a = img224.astype(np.float32) / 255.0
    return ((a - MEAN) / STD).transpose(2, 0, 1)[None].astype(np.float32)


def laplacian_var(gray: np.ndarray) -> float:
    """scipy.ndimage.laplace (mode='reflect') ile aynı: 4-komşu Laplace, kenarda simetrik yansıtma; varyans."""
    p = np.pad(gray, 1, mode="symmetric")
    lap = p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] - 4.0 * gray
    return float(lap.var())


def quality(img224: np.ndarray) -> dict:
    g = img224.astype(np.float32) @ GRAY
    return {"blur_score": round(laplacian_var(g), 2), "brightness": round(float(g.mean()), 2)}


def quality_problem(q: dict, cfg: dict) -> Optional[str]:
    k = cfg["kalite"]
    if q["blur_score"] < k["bulaniklik_min"]:
        return "blur"
    if q["brightness"] < k["parlaklik_min"]:
        return "dark"
    if q["brightness"] > k["parlaklik_max"]:
        return "bright"
    return None


def gate_threshold(cfg: dict, gate_file: str) -> float:
    """Gate dosyasına göre eşik (yüzde). Tanımsız gate için argmax (%50)."""
    stem = gate_file.rsplit(".", 1)[0]
    return float(cfg["gate"].get(stem, {}).get("esik_yuzde", 50.0))


def is_uncertain(max_prob: float, plant_selected: bool, cfg: dict) -> bool:
    key = "bitki_secili" if plant_selected else "bitki_secilmedi"
    return max_prob < float(cfg["guven"][key])
