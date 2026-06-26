# Ceviz Hastalık Tespiti

Ceviz yapraklarındaki hastalıkları tespit eden bitirme projesi. İki aşamalı (gate + sınıflandırma) derin öğrenme mimarisi, FastAPI backend ve Flutter mobil uygulama içerir.

## Proje Yapısı

```
├── backend/          # FastAPI sunucusu (walnut-disease-api)
├── walnut_app/       # Flutter mobil uygulama
├── models/           # Eğitilmiş PyTorch modelleri
├── notebooks/        # Jupyter notebook'lar
├── utils/            # Yardımcı modüller
├── figures/          # Rapor grafikleri
├── train.py          # Hastalık modeli eğitimi
├── train_gate.py     # Gate modeli eğitimi
└── test_pipeline.py  # Pipeline testleri
```

## Kurulum

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Mobil Uygulama

```bash
cd walnut_app
flutter pub get
flutter run
```

### Model Eğitimi

```bash
# Veri setini data/ klasörüne yerleştirin
python train_gate.py
python train.py
```

## Modeller

| Model | Dosya | Açıklama |
|-------|-------|----------|
| Gate | `best_model_gate.pth` | Ceviz yaprağı doğrulama (binary) |
| Sınıflandırma | `best_model_efficientnet.pth` | 5 sınıflı hastalık tespiti |

## Dokümantasyon

- [RAPOR.md](RAPOR.md) — Teknik rapor
- [FINAL_RAPOR.md](FINAL_RAPOR.md) — Bitirme raporu
- [GATE_DETAY.md](GATE_DETAY.md) — Gate modeli detayları
- [HASTALIK_MODELI_DETAY.md](HASTALIK_MODELI_DETAY.md) — Sınıflandırma modeli
- [MOBIL_DETAY.md](MOBIL_DETAY.md) — Mobil uygulama

## Notlar

- `data/` klasörü boyut nedeniyle repoya dahil değildir; eğitim için yerel olarak indirilmelidir.
- APK dosyası (`CevizHastalik.apk`) release olarak ayrı paylaşılabilir.
