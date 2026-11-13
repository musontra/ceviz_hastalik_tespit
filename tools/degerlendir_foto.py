# -*- coding: utf-8 -*-
"""Gerçek fotoğraf değerlendirme betiği — YALNIZ RAPORLAMA (eğitim ya da model seçimi için kullanılmaz).

Girdi: bir klasör + etiket CSV'si (sütunlar: dosya, bitki, beklenen_sinif). `bitki` plant_map anahtarı ("Walnut") ya da
Türkçe adı ("ceviz") olabilir, boş bırakılabilir; `beklenen_sinif` 52 sınıf adlarından biri ya da "bilinmiyor".
Backend'in ONNX yolunu (backend/main_onnx.py: aynı ön işleme, gate, bitki maskesi, plant_warning eşiği) kullanır; torch gerekmez.
İsteğe bağlı --model2 <onnx>: aynı fotoğraflarda ikinci bir 52 sınıflı ONNX modeli (ör. V3) de çalıştırılır; gate ortaktır.
Çıktı: <cikti>/sonuc.csv (görüntü başına) ve <cikti>/ozet.md (tablo + kısa özet; iki model modunda karşılaştırma).

Örnek: venv\\Scripts\\python tools\\degerlendir_foto.py --klasor fotolar --etiket fotolar\\etiket.csv --cikti fotolar_sonuc
        [--model2 models\\faz3\\v3_onnx\\V3_fold4.onnx]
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
MODEL_ALANLARI = ["tahmin_bitki", "tahmin_bitki_yuzde", "secilen_bitki_yuzde", "plant_warning", "top1", "top1_yuzde",
                  "top2", "top2_yuzde", "top3", "top3_yuzde", "top1_dogru"]
TEMEL = ["dosya", "bitki", "beklenen_sinif", "durum", "gate_yuzde", "gate_kabul"]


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


def model_alanlari(mo, session, x, plant, beklenen: str, on: str) -> dict:
    """Bir 52 sınıflı ONNX oturumu için: tahmin edilen bitki, seçilen bitki olasılığı, uyarı, bitki seçimli top-3."""
    logits = session.run(None, {"input": x})[0][0]
    full = mo.softmax(logits)
    pl_mass = {p: float(full[idx].sum()) for p, idx in mo.PLANT_CLASSES.items()}
    top_pl = max(pl_mass, key=pl_mass.get)
    probs = mo.class_probs(logits, plant)
    top = np.argsort(-probs)[:3]
    out = {f"{on}tahmin_bitki": mo.PLANT_TR[top_pl], f"{on}tahmin_bitki_yuzde": round(100 * pl_mass[top_pl], 2),
           f"{on}secilen_bitki_yuzde": round(100 * pl_mass[plant], 2) if plant else "",
           f"{on}plant_warning": mo.plant_warning(logits, plant) if plant else ""}
    for k, i in enumerate(top, 1):
        out[f"{on}top{k}"], out[f"{on}top{k}_yuzde"] = mo.CLASS_NAMES[i], round(100 * float(probs[i]), 2)
    if beklenen and beklenen != "bilinmiyor":
        out[f"{on}top1_dogru"] = mo.CLASS_NAMES[top[0]] == beklenen
    return out


def degerlendir(mo, path: Path, bitki: str, beklenen: str, session2=None) -> dict:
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
    row |= {"durum": "tamam", "gate_yuzde": round(gate, 2), "gate_kabul": gate >= mo.GATE_THRESHOLD}
    row |= model_alanlari(mo, mo.session, x, plant, beklenen, "")
    if session2 is not None:
        row |= model_alanlari(mo, session2, x, plant, beklenen, "m2_")
        row["ayni_karar"] = row["top1"] == row["m2_top1"]
    return row


def yesno(v) -> str:
    return {True: "evet", False: "hayır"}.get(v, "—")


def ozet(rows: list[dict], cikti: Path, m2: str | None) -> None:
    ok = [r for r in rows if r.get("durum") == "tamam"]
    etiketli = [r for r in ok if "top1_dogru" in r]
    secimli = [r for r in ok if r["plant_warning"] != ""]
    L = ["# Gerçek fotoğraf değerlendirmesi (yalnız raporlama)", "",
         "Bu çıktı eğitim ya da model seçimi için kullanılmaz. Model 1: backend/models (ONNX, 52 sınıf, models/v4) + gate_12_v4"
         + (f"; model 2: `{m2}` (gate ortak)." if m2 else "."), "",
         f"- Görüntü: {len(rows)}; işlenen: {len(ok)}; okunamayan / geçersiz: {len(rows) - len(ok)}",
         f"- Gate kabulü: {sum(r['gate_kabul'] for r in ok)} / {len(ok)}",
         f"- Bitki seçili görüntülerde uyarı (model 1): {sum(r['plant_warning'] is True for r in secimli)} / {len(secimli)}",
         (f"- Beklenen sınıfı bilinenlerde top-1 doğru (model 1): {sum(r['top1_dogru'] for r in etiketli)} / {len(etiketli)}"
          if etiketli else "- Beklenen sınıfı bilinen görüntü yok")]
    if m2:
        L += [f"- Bitki seçili görüntülerde uyarı (model 2): {sum(r['m2_plant_warning'] is True for r in secimli)} / {len(secimli)}",
              f"- İki model aynı top-1 kararı: {sum(r['ayni_karar'] for r in ok)} / {len(ok)}"]
        if etiketli:
            a = [r["top1_dogru"] for r in etiketli]
            b = [r["m2_top1_dogru"] for r in etiketli]
            n = len(a)
            L += [f"- Beklenen sınıfı bilinenlerde top-1 doğru (model 2): {sum(b)} / {n}",
                  f"- Eşleştirilmiş: ikisi de doğru {sum(x and y for x, y in zip(a, b))}, yalnız model 1 doğru "
                  f"{sum(x and not y for x, y in zip(a, b))}, yalnız model 2 doğru {sum(y and not x for x, y in zip(a, b))}, "
                  f"ikisi de yanlış {sum(not x and not y for x, y in zip(a, b))}; fark (model 2 − model 1) "
                  f"{100 * (sum(b) - sum(a)) / n:+.1f} puan (n = {n}; küçük örneklemde aralık hesaplanmadı)"]
    L += ["", "| dosya | bitki | gate % | kabul | tahmin bitki (%) | seçilen bitki % | uyarı | top-1 (%) | top-2 | top-3 | beklenen | doğru |"
          + (" model 2 top-1 (%) | m2 uyarı | m2 doğru | aynı karar |" if m2 else ""),
          "|---|---|---|---|---|---|---|---|---|---|---|---|" + ("---|---|---|---|" if m2 else "")]
    for r in rows:
        if r.get("durum") != "tamam":
            L.append(f"| {r['dosya']} | {r['bitki']} | — | — | — | — | — | {r['durum']} | — | — | {r['beklenen_sinif']} | — |"
                     + (" — | — | — | — |" if m2 else ""))
            continue
        line = (f"| {r['dosya']} | {r['bitki'] or '—'} | {r['gate_yuzde']} | {yesno(r['gate_kabul'])} | "
                f"{r['tahmin_bitki']} ({r['tahmin_bitki_yuzde']}) | "
                f"{'—' if r['secilen_bitki_yuzde'] == '' else r['secilen_bitki_yuzde']} | {yesno(r['plant_warning'])} | "
                f"{r['top1']} ({r['top1_yuzde']}) | {r['top2']} | {r['top3']} | {r['beklenen_sinif'] or '—'} | {yesno(r.get('top1_dogru'))} |")
        if m2:
            line += (f" {r['m2_top1']} ({r['m2_top1_yuzde']}) | {yesno(r['m2_plant_warning'])} | {yesno(r.get('m2_top1_dogru'))} | "
                     f"{yesno(r['ayni_karar'])} |")
        L.append(line)
    if m2:
        farkli = [r for r in ok if not r["ayni_karar"]]
        L += ["", f"## İki modelin farklı karar verdiği satırlar ({len(farkli)})", ""]
        L += [f"- {r['dosya']}: model 1 {r['top1']} ({r['top1_yuzde']}), model 2 {r['m2_top1']} ({r['m2_top1_yuzde']})" for r in farkli] or ["- yok"]
    L += ["", "Not: gate'in reddettiği (kabul = hayır) görüntüler backend'de HTTP 422 alır; burada yine de tahmin gösterilir.", ""]
    (cikti / "ozet.md").write_text("\n".join(L), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Gerçek fotoğraf değerlendirme (yalnız raporlama)")
    ap.add_argument("--klasor", type=Path, required=True)
    ap.add_argument("--etiket", type=Path, required=True, help="CSV: dosya, bitki, beklenen_sinif")
    ap.add_argument("--cikti", type=Path, required=True)
    ap.add_argument("--model2", type=Path, default=None, help="isteğe bağlı ikinci 52 sınıflı ONNX (ör. V3)")
    a = ap.parse_args()
    klasor, etiket, cikti = a.klasor.resolve(), a.etiket.resolve(), a.cikti.resolve()
    cikti.mkdir(parents=True, exist_ok=True)
    mo = load_backend()
    session2 = None
    if a.model2:
        import onnxruntime as ort
        session2 = ort.InferenceSession(str(a.model2.resolve()), providers=["CPUExecutionProvider"])
    with open(etiket, encoding="utf-8-sig") as f:
        items = list(csv.DictReader(f))
    rows = [degerlendir(mo, klasor / it["dosya"], (it.get("bitki") or "").strip(), (it.get("beklenen_sinif") or "").strip(), session2)
            for it in items]
    fields = TEMEL + MODEL_ALANLARI + ([f"m2_{k}" for k in MODEL_ALANLARI] + ["ayni_karar"] if a.model2 else [])
    with open(cikti / "sonuc.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    ozet(rows, cikti, str(a.model2) if a.model2 else None)
    print(f"{len(rows)} görüntü → {cikti / 'sonuc.csv'}, {cikti / 'ozet.md'}")


if __name__ == "__main__":
    main()
