"""
download_negatives.py
─────────────────────
Gate (ceviz yaprağı mı?) modelinin NEGATİF sınıfı için "ceviz yaprağı OLMAYAN"
çeşitli görüntüleri indirir ve  data/negative/  altında toplar.

Kaynaklar (hepsi auth gerektirmez):
  • Imagenette  -> günlük nesneler / sahneler   (genel sağlamlık)
  • Flowers102  -> çiçek / bitki                (başka bitkileri ceviz sanmasın)
  • Imagewoof   -> hayvan / kürk dokuları        (kahverengi/siyah doku çeşitliliği)
  • Sentetik    -> koyu kahverengi/siyah dokular (asıl hata senaryosu: koyu fotoğraf)

Kullanım:
    python download_negatives.py
"""

import os
import io
import tarfile
import random
import urllib.request

import numpy as np
from PIL import Image, ImageFilter
from tqdm import tqdm

# ─── AYARLAR ────────────────────────────────────────────────────────────────
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
NEG_DIR      = os.path.join(BASE_DIR, "data", "negative")
DL_DIR       = os.path.join(BASE_DIR, "data", "_downloads")   # ham .tgz / açılan klasörler

IMG_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".webp", ".JPEG", ".JPG")

# Her kaynaktan kaç görüntü alınacağı (pozitif ~4000'e dengeli olacak şekilde)
SOURCES = {
    "imagenette": {
        "url":   "https://s3.amazonaws.com/fast-ai-imageclas/imagenette2-320.tgz",
        "count": 1400,
    },
    "flowers": {
        "url":   "https://thor.robots.ox.ac.uk/flowers/102/102flowers.tgz",
        "count": 1400,
    },
    "imagewoof": {
        "url":   "https://s3.amazonaws.com/fast-ai-imageclas/imagewoof2-320.tgz",
        "count": 800,
    },
}
SYNTHETIC_COUNT = 500   # sentetik koyu/kahverengi doku sayısı
IMG_SIZE        = 256   # diske kaydedilen negatiflerin kenar boyutu

random.seed(42)
np.random.seed(42)


# ─── YARDIMCI: indirme (ilerleme çubuklu) ───────────────────────────────────
def download(url: str, dst: str):
    if os.path.exists(dst) and os.path.getsize(dst) > 1_000_000:
        print(f"  zaten indirilmiş: {os.path.basename(dst)}")
        return
    print(f"  indiriliyor: {url}")
    with urllib.request.urlopen(url) as resp:
        total = int(resp.headers.get("Content-Length", 0))
        with open(dst, "wb") as f, tqdm(total=total, unit="B", unit_scale=True, leave=False) as bar:
            while True:
                chunk = resp.read(1 << 16)
                if not chunk:
                    break
                f.write(chunk)
                bar.update(len(chunk))


def extract_tgz(tgz_path: str, out_dir: str):
    marker = out_dir + ".extracted"
    if os.path.exists(marker):
        print(f"  zaten açılmış: {os.path.basename(out_dir)}")
        return
    print(f"  açılıyor: {os.path.basename(tgz_path)}")
    with tarfile.open(tgz_path, "r:gz") as tar:
        tar.extractall(out_dir)
    open(marker, "w").close()


def list_images(root: str):
    paths = []
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if fn.endswith(IMG_EXTS):
                paths.append(os.path.join(dirpath, fn))
    return paths


def save_resized(src_path: str, dst_path: str):
    """Görüntüyü RGB'ye çevirip kareye getirir ve kaydeder. Hatalıysa False."""
    try:
        img = Image.open(src_path).convert("RGB")
        img = img.resize((IMG_SIZE, IMG_SIZE))
        img.save(dst_path, "JPEG", quality=90)
        return True
    except Exception:
        return False


# ─── SENTETİK KOYU / KAHVERENGİ DOKULAR ─────────────────────────────────────
def make_synthetic_dark(idx: int) -> Image.Image:
    """Kahverengi-siyah aralıkta rastgele düz/gradyan/gürültülü doku üretir."""
    mode = idx % 3
    h = w = IMG_SIZE

    if mode == 0:  # düz koyu renk + hafif gürültü
        base = np.array([random.randint(20, 110),
                         random.randint(10, 70),
                         random.randint(0, 50)], dtype=np.float32)
        noise = np.random.normal(0, 12, (h, w, 3)).astype(np.float32)
        arr = np.clip(base + noise, 0, 255).astype(np.uint8)

    elif mode == 1:  # dikey/yatay gradyan (koyu tonlar)
        c1 = np.array([random.randint(0, 60),  random.randint(0, 40),  random.randint(0, 30)])
        c2 = np.array([random.randint(60, 140), random.randint(30, 90), random.randint(10, 60)])
        t = np.linspace(0, 1, w)[None, :, None] if random.random() < 0.5 else np.linspace(0, 1, h)[:, None, None]
        arr = (c1 * (1 - t) + c2 * t).astype(np.uint8)
        arr = np.broadcast_to(arr, (h, w, 3)).copy()
        arr = np.clip(arr + np.random.normal(0, 8, (h, w, 3)), 0, 255).astype(np.uint8)

    else:  # kahverengi tonlu yoğun gürültü (yaprak/toprak dokusu izlenimi)
        r = np.random.normal(80, 35, (h, w))
        g = np.random.normal(50, 25, (h, w))
        b = np.random.normal(25, 18, (h, w))
        arr = np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)

    img = Image.fromarray(arr)
    if random.random() < 0.6:
        img = img.filter(ImageFilter.GaussianBlur(radius=random.uniform(0.5, 2.5)))
    return img


# ─── ANA AKIŞ ────────────────────────────────────────────────────────────────
def main():
    os.makedirs(DL_DIR, exist_ok=True)
    os.makedirs(NEG_DIR, exist_ok=True)

    total_saved = 0

    for name, cfg in SOURCES.items():
        print(f"\n=== {name} ===")
        out_sub = os.path.join(NEG_DIR, name)
        os.makedirs(out_sub, exist_ok=True)

        tgz_path = os.path.join(DL_DIR, name + ".tgz")
        ext_dir  = os.path.join(DL_DIR, name)

        download(cfg["url"], tgz_path)
        extract_tgz(tgz_path, ext_dir)

        imgs = list_images(ext_dir)
        random.shuffle(imgs)
        print(f"  bulunan görüntü: {len(imgs)} | hedef: {cfg['count']}")

        saved = 0
        for p in tqdm(imgs, desc=f"  {name} kopyalanıyor", leave=False):
            if saved >= cfg["count"]:
                break
            dst = os.path.join(out_sub, f"{name}_{saved:05d}.jpg")
            if save_resized(p, dst):
                saved += 1
        print(f"  kaydedildi: {saved}")
        total_saved += saved

    # ── Sentetik koyu/kahverengi dokular ──
    print(f"\n=== synthetic_dark ===")
    syn_dir = os.path.join(NEG_DIR, "synthetic_dark")
    os.makedirs(syn_dir, exist_ok=True)
    for i in tqdm(range(SYNTHETIC_COUNT), desc="  üretiliyor", leave=False):
        img = make_synthetic_dark(i)
        img.save(os.path.join(syn_dir, f"synthetic_{i:05d}.jpg"), "JPEG", quality=90)
    print(f"  üretildi: {SYNTHETIC_COUNT}")
    total_saved += SYNTHETIC_COUNT

    print(f"\n✅ Toplam negatif görüntü: {total_saved}")
    print(f"📁 Konum: {NEG_DIR}")
    print("\nİndirilen ham dosyalar data/_downloads/ altında — istersen silebilirsin.")


if __name__ == "__main__":
    main()
