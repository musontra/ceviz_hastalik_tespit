"""
make_figures.py
───────────────
Rapor için Şekil 1 (genel sistem mimarisi) ve Şekil 2 (iki aşamalı akış şeması)
PNG görsellerini üretir.

Çıktı:
    figures/sekil1_mimari.png
    figures/sekil2_akis.png
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

os.makedirs("figures", exist_ok=True)

# Renkler
C_BOX   = "#E8F0FE"   # açık mavi
C_EDGE  = "#1A73E8"   # mavi
C_MODEL = "#E6F4EA"   # açık yeşil
C_MEDGE = "#188038"   # yeşil
C_REJ   = "#FCE8E6"   # açık kırmızı
C_REDGE = "#D93025"   # kırmızı
C_OK    = "#FEF7E0"   # açık sarı
C_OEDGE = "#F9AB00"   # sarı


def box(ax, x, y, w, h, text, fc, ec, fontsize=11, bold=False):
    p = FancyBboxPatch((x, y), w, h,
                       boxstyle="round,pad=0.02,rounding_size=0.08",
                       linewidth=1.8, facecolor=fc, edgecolor=ec)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize, fontweight="bold" if bold else "normal",
            color="#202124", wrap=True)


def arrow(ax, x1, y1, x2, y2, text=None, color="#5F6368", text_dx=0.0, text_dy=0.12):
    a = FancyArrowPatch((x1, y1), (x2, y2),
                        arrowstyle="-|>", mutation_scale=18,
                        linewidth=1.8, color=color)
    ax.add_patch(a)
    if text:
        ax.text((x1 + x2) / 2 + text_dx, (y1 + y2) / 2 + text_dy, text,
                ha="center", va="center", fontsize=9, color=color, style="italic")


# ════════════════════════════════════════════════════════════════════════════
# ŞEKİL 1 — GENEL SİSTEM MİMARİSİ
# ════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8.5, 4.2))
ax.set_xlim(0, 12)
ax.set_ylim(0, 6)
ax.axis("off")

# Katman kutuları
box(ax, 0.4, 2.2, 2.6, 1.6, "Mobil İstemci\n(Flutter)\n\nKamera / Galeri", C_BOX, C_EDGE, 11, True)
box(ax, 4.2, 2.2, 2.6, 1.6, "Sunucu (API)\n(FastAPI)\n\n/predict", C_BOX, C_EDGE, 11, True)

# Model katmanı (büyük kutu içinde iki model)
box(ax, 8.0, 1.4, 3.6, 3.2, "", C_MODEL, C_MEDGE, 11)
ax.text(9.8, 4.25, "Model Katmanı (PyTorch)", ha="center", va="center",
        fontsize=10.5, fontweight="bold", color="#188038")
box(ax, 8.35, 2.85, 2.9, 1.0, "1) Gate Modeli\n(ceviz yaprağı mı?)", "#FFFFFF", C_MEDGE, 10)
box(ax, 8.35, 1.65, 2.9, 1.0, "2) Hastalık Modeli\n(EfficientNet-B0)", "#FFFFFF", C_MEDGE, 10)
arrow(ax, 9.8, 2.85, 9.8, 2.65, color=C_MEDGE)

# Oklar (istek / yanıt)
arrow(ax, 3.0, 3.3, 4.2, 3.3, "görüntü (HTTP)", color="#5F6368", text_dy=0.28)
arrow(ax, 4.2, 2.7, 3.0, 2.7, "sonuç (JSON)", color="#5F6368", text_dy=-0.28)
arrow(ax, 6.8, 3.3, 8.0, 3.3, "tensör", color="#5F6368", text_dy=0.28)
arrow(ax, 8.0, 2.7, 6.8, 2.7, "tahmin / ret", color="#5F6368", text_dy=-0.28)

ax.set_title("", fontsize=12)
plt.tight_layout()
plt.savefig("figures/sekil1_mimari.png", dpi=200, bbox_inches="tight")
plt.close()


# ════════════════════════════════════════════════════════════════════════════
# ŞEKİL 2 — İKİ AŞAMALI AKIŞ ŞEMASI
# ════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(6.4, 8.4))
ax.set_xlim(0, 10)
ax.set_ylim(0, 14)
ax.axis("off")

CX = 5.6  # ana sütun merkezi

# Giriş
box(ax, CX - 2.0, 12.4, 4.0, 1.1, "Kullanıcı Görüntüsü", C_BOX, C_EDGE, 11, True)
arrow(ax, CX, 12.4, CX, 11.8, color="#5F6368")

# Aşama 1
box(ax, CX - 2.6, 10.3, 5.2, 1.5, "AŞAMA 1: GATE MODELİ\n“Bu bir ceviz yaprağı mı?”",
    C_MODEL, C_MEDGE, 11, True)
arrow(ax, CX, 10.3, CX, 9.7, color="#5F6368")

# Karar (eşik)
box(ax, CX - 2.2, 8.2, 4.4, 1.5, "Ceviz yaprağı olasılığı\n≥ %60 ?", C_OK, C_OEDGE, 11, True)

# Hayır kolu -> Ret (sola, çakışmasız)
box(ax, 0.1, 8.2, 2.9, 1.5, "RET (HTTP 422)\n“Ceviz yaprağı\ntespit edilemedi”",
    C_REJ, C_REDGE, 9.5, True)
arrow(ax, CX - 2.2, 8.95, 3.0, 8.95, "Hayır", color=C_REDGE, text_dy=0.32)

# Evet kolu -> Aşama 2
arrow(ax, CX, 8.2, CX, 7.6, "Evet", color=C_MEDGE, text_dx=0.5)
box(ax, CX - 2.6, 6.1, 5.2, 1.5, "AŞAMA 2: HASTALIK MODELİ\n(EfficientNet-B0, 5 sınıf)",
    C_MODEL, C_MEDGE, 11, True)
arrow(ax, CX, 6.1, CX, 5.5, color="#5F6368")

# Sonuç
box(ax, CX - 3.0, 3.7, 6.0, 1.6,
    "SONUÇ (HTTP 200)\nSağlıklı / Hastalık türü\n+ güven + tedavi önerisi",
    C_OK, C_OEDGE, 10, True)
arrow(ax, CX, 3.7, CX, 3.1, color="#5F6368")

# Sınıf etiketleri (iki satır, taşmasız)
box(ax, 0.3, 1.2, 9.4, 1.7,
    "Olası sınıflar:\nAntraknoz · Yaprak Leke · Parmakçık Akarı\nKurşun Deliği · Sağlıklı",
    "#F1F3F4", "#9AA0A6", 9)

plt.tight_layout()
plt.savefig("figures/sekil2_akis.png", dpi=200, bbox_inches="tight")
plt.close()

print("OK -> figures/sekil1_mimari.png, figures/sekil2_akis.png")
