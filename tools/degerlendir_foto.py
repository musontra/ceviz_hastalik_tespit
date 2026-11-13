# -*- coding: utf-8 -*-
"""Gerçek fotoğraf değerlendirme betiği — YALNIZ RAPORLAMA (eğitim ya da model seçimi için kullanılmaz).

Girdi: bir klasör + etiket CSV'si (sütunlar: dosya, bitki, beklenen_sinif). `bitki` plant_map anahtarı ("Walnut") ya da
Türkçe adı ("ceviz") olabilir, boş bırakılabilir; `beklenen_sinif` 52 sınıf adlarından biri ya da "bilinmiyor".
Backend'in ONNX yolunu (backend/main_onnx.py: aynı ön işleme, gate, bitki maskesi, plant_warning eşiği) kullanır; torch gerekmez.
Çıktı: <cikti>/sonuc.csv (görüntü başına) ve <cikti>/ozet.md (tablo + kısa özet).

Örnek: venv\\Scripts\\python tools\\degerlendir_foto.py --klasor fotolar --etiket fotolar\\etiket.csv --cikti fotolar_sonuc
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PRJ = Path(__file__).resolve().parents[1]
ALANLAR = ["dosya", "bitki", "beklenen_sinif", "durum", "gate_yuzde", "gate_kabul", "tahmin_bitki", "tahmin_bitki_yuzde",
           "secilen_bitki_yuzde", "plant_warning", "top1", "top1_yuzde", "top2", "top2_yuzde", "top3", "top3_yuzde",
           "top1_dogru"]


def load_backend():
    """backend/main_onnx.py modelleri göreli yoldan yükler; içe aktarma sırasında çalışma dizini backend/ olmalı."""
    cwd = os.getcwd()
    os.chdir(PRJ / "backend")
    sys.path.insert(0, str(PRJ / "backend"))
    try:
        import main_onnx
    finally:
        os.chdir(cwd)
    return main_onnx


def degerlendir(mo, path: Path, bitki: str, beklenen: str) -> dict:
    row = {"dosya": path.name, "bitki": bitki, "beklenen_sinif": beklenen}
    try:
        with Image.open(path) as im:
            x = mo.preprocess(im)
    except Exception as e:  # okunamayan dosya raporlanır, betik durmaz
        return row | {"durum": f"okunamadı: {e}"}
    try:
        plant = mo.resolve_plant(bitki or None)
    except Exception:
        return row | {"durum": "geçersiz bitki adı"}
    gate = mo.run_gate(x)
    logits = mo.session.run(None, {"input": x})[0][0]
    full = mo.softmax(logits)
    pl_mass = {p: float(full[idx].sum()) for p, idx in mo.PLANT_CLASSES.items()}
    top_pl = max(pl_mass, key=pl_mass.get)
    probs = mo.class_probs(logits, plant)
    top = np.argsort(-probs)[:3]
    row |= {"durum": "tamam", "gate_yuzde": round(gate, 2), "gate_kabul": gate >= mo.GATE_THRESHOLD,
            "tahmin_bitki": mo.PLANT_TR[top_pl], "tahmin_bitki_yuzde": round(100 * pl_mass[top_pl], 2),
            "secilen_bitki_yuzde": round(100 * pl_mass[plant], 2) if plant else "",
            "plant_warning": mo.plant_warning(logits, plant) if plant else ""}
    for k, i in enumerate(top, 1):
        row[f"top{k}"], row[f"top{k}_yuzde"] = mo.CLASS_NAMES[i], round(100 * float(probs[i]), 2)
    if beklenen and beklenen != "bilinmiyor":
        row["top1_dogru"] = mo.CLASS_NAMES[top[0]] == beklenen
    return row


def ozet(rows: list[dict], cikti: Path) -> None:
    ok = [r for r in rows if r.get("durum") == "tamam"]
    etiketli = [r for r in ok if "top1_dogru" in r]
    secimli = [r for r in ok if r["plant_warning"] != ""]
    L = ["# Gerçek fotoğraf değerlendirmesi (yalnız raporlama)", "",
         "Bu çıktı eğitim ya da model seçimi için kullanılmaz. Model: backend/models (ONNX, 52 sınıf + gate_12_v4).", "",
         f"- Görüntü: {len(rows)}; işlenen: {len(ok)}; okunamayan / geçersiz: {len(rows) - len(ok)}",
         f"- Gate kabulü: {sum(r['gate_kabul'] for r in ok)} / {len(ok)}",
         f"- Bitki seçili görüntülerde uyarı: {sum(r['plant_warning'] is True for r in secimli)} / {len(secimli)}",
         (f"- Beklenen sınıfı bilinenlerde top-1 doğru: {sum(r['top1_dogru'] for r in etiketli)} / {len(etiketli)}"
          if etiketli else "- Beklenen sınıfı bilinen görüntü yok"), "",
         "| dosya | bitki | gate % | kabul | tahmin bitki (%) | seçilen bitki % | uyarı | top-1 (%) | top-2 | top-3 | beklenen | doğru |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r.get("durum") != "tamam":
            L.append(f"| {r['dosya']} | {r['bitki']} | — | — | — | — | — | {r['durum']} | — | — | {r['beklenen_sinif']} | — |")
            continue
        warn = {True: "evet", False: "hayır"}.get(r["plant_warning"], "—")
        dogru = {True: "evet", False: "hayır"}.get(r.get("top1_dogru"), "—")
        L.append(f"| {r['dosya']} | {r['bitki'] or '—'} | {r['gate_yuzde']} | {'evet' if r['gate_kabul'] else 'hayır'} | "
                 f"{r['tahmin_bitki']} ({r['tahmin_bitki_yuzde']}) | "
                 f"{'—' if r['secilen_bitki_yuzde'] == '' else r['secilen_bitki_yuzde']} | {warn} | "
                 f"{r['top1']} ({r['top1_yuzde']}) | {r['top2']} | {r['top3']} | {r['beklenen_sinif'] or '—'} | {dogru} |")
    L += ["", "Not: gate'in reddettiği (kabul = hayır) görüntüler backend'de HTTP 422 alır; burada yine de tahmin gösterilir.", ""]
    (cikti / "ozet.md").write_text("\n".join(L), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Gerçek fotoğraf değerlendirme (yalnız raporlama)")
    ap.add_argument("--klasor", type=Path, required=True)
    ap.add_argument("--etiket", type=Path, required=True, help="CSV: dosya, bitki, beklenen_sinif")
    ap.add_argument("--cikti", type=Path, required=True)
    a = ap.parse_args()
    klasor, etiket, cikti = a.klasor.resolve(), a.etiket.resolve(), a.cikti.resolve()
    cikti.mkdir(parents=True, exist_ok=True)
    mo = load_backend()
    with open(etiket, encoding="utf-8-sig") as f:
        items = list(csv.DictReader(f))
    rows = [degerlendir(mo, klasor / it["dosya"], (it.get("bitki") or "").strip(), (it.get("beklenen_sinif") or "").strip())
            for it in items]
    with open(cikti / "sonuc.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ALANLAR, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    ozet(rows, cikti)
    print(f"{len(rows)} görüntü → {cikti / 'sonuc.csv'}, {cikti / 'ozet.md'}")


if __name__ == "__main__":
    main()
