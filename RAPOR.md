# Ceviz Hastalık Tespiti — 2 Aşamalı Model Raporu

> Bu belge, projeye eklenen **"ceviz yaprağı doğrulama (gate)"** aşamasını ve nedenlerini
> sunum/savunma için anlatır. Amaç: konuya tam hakim olmak.

---

## 1. Problem (Neyi Çözdük?)

### 1.1 Belirti
Uygulama, **ceviz yaprağı içermeyen** bir fotoğrafla test edildiğinde bile (örneğin
kahverengi/siyah tonların yoğun olduğu herhangi bir görüntü) **yüksek güvenle "hastalıklı"**
diyor ve bir hastalık çeşidi atıyordu.

### 1.2 Kök Neden — "Kapalı Küme (Closed-Set) Problemi"
Eski sistemde **tek bir model** vardı ve bu model yalnızca **5 sınıf** biliyordu:

```
Walnut_Anthracnose, Walnut_Blotch, Walnut_Gall_Mite, Walnut_Normal, Walnut_Shot_hole
```

Bir sınıflandırma modelinin çıkışında **Softmax** fonksiyonu kullanılır. Softmax,
toplamı **%100 olan** olasılıklar üretir — yani modele ne verirseniz verin, olasılığı
**bildiği 5 sınıfa dağıtmak ZORUNDADIR**. Modelin "bunların hiçbiri değil" deme şansı yoktur.

> **Savunmada anahtar cümle:** *"Model eğitim sırasında hiç 'ceviz dışı' örnek görmediği
> için, ceviz dışı bir görüntüyü reddetmeyi öğrenemez; en çok benzettiği hastalık sınıfına
> yüksek güvenle atar."*

Ceviz hastalıkları renk olarak kahverengi-siyah aralığında olduğundan, model herhangi bir
koyu/kahverengi dokuyu bir hastalığa benzetiyordu.

### 1.3 Eski Çözüm Neden Yetersizdi?
Eski kodda `CONFIDENCE_THRESHOLD = 70` vardı: "güven %70'in altındaysa reddet". Ama bu
çalışmıyordu, çünkü model **yanlış olduğunda bile %99 emindi**. Güven eşiği, modelin
emin olmadığı durumları eler; ancak burada model emin ama yanlıştı.

---

## 2. Çözüm — 2 Aşamalı (Two-Stage) Mimari

Tek bir modele "her şeyi" yaptırmak yerine, görevi **iki uzman modele** böldük:

```
                    ┌─────────────────────────────┐
   Kullanıcı  ───►  │  AŞAMA 1: GATE MODELİ        │
   fotoğrafı        │  "Bu bir ceviz yaprağı mı?"  │
                    │  (binary: 2 sınıf)           │
                    └───────────────┬─────────────┘
                                    │
                  ceviz değil ◄─────┤─────► ceviz yaprağı
                  (REDDET, 422)     │       (devam et)
                                    ▼
                    ┌─────────────────────────────┐
                    │  AŞAMA 2: HASTALIK MODELİ    │
                    │  "Sağlıklı mı? Hangi          │
                    │   hastalık?" (5 sınıf)       │
                    └─────────────────────────────┘
```

- **Aşama 1 (Gate / Kapı):** Yeni eğitilen ikili (binary) sınıflandırıcı.
  `walnut_leaf` (ceviz yaprağı) vs `not_walnut_leaf` (ceviz değil). Görüntü ceviz
  yaprağı değilse, sistem **hastalık modelini hiç çalıştırmadan** görüntüyü reddeder.
- **Aşama 2 (Hastalık):** **Mevcut model hiç değişmedi.** Sadece, artık önüne yalnızca
  gerçek ceviz yaprakları geldiği için güvenle çalışıyor.

> **Neden ayrı model, neden tek modele 6. sınıf eklemedik?**
> Ayrı gate modeli daha esnek ve açıklanabilir; mevcut (iyi çalışan) hastalık modelini
> yeniden eğitme riski olmadan, "ceviz mi değil mi" kararını bağımsız iyileştirebiliriz.

---

## 3. Gate Modeli İçin Veri (En Kritik Kısım)

İkili bir model eğitmek için iki sınıfa örnek lazımdı:

| Sınıf | Kaynak | Adet |
|---|---|---|
| **walnut_leaf** (pozitif) | Mevcut `data/train/` — 5 hastalık sınıfının **tümü** | **4.022** |
| **not_walnut_leaf** (negatif) | Aşağıdaki 4 kaynaktan derlendi | **4.100** |

### 3.1 Negatif Veri Kaynakları (`download_negatives.py`)
Model "ceviz dışı"nı genelleyebilmesi için **çeşitlilik** şarttı:

| Kaynak | İçerik | Adet | Amaç |
|---|---|---|---|
| **Imagenette** | Günlük nesneler/sahneler | 1.400 | Genel "ceviz değil" kavramı |
| **Flowers102** | Çiçek / bitki | 1.400 | "Her yeşil bitkiyi ceviz sanma" |
| **Imagewoof** | Hayvan / kürk dokuları | 800 | Kahverengi/siyah doku çeşitliliği |
| **Sentetik dokular** | Koyu kahverengi/siyah üretilmiş dokular | 500 | **Asıl hata senaryosuna doğrudan karşı önlem** |

> **Savunmada anahtar nokta:** Negatif veriye özellikle **koyu kahverengi/siyah sentetik
> dokular** ekledik. Bunlar, projenin yaşadığı tam hata senaryosunu temsil ediyor; böylece
> model "koyu renkli ≠ ceviz hastalığı" ilişkisini açıkça öğrendi.

Veri dengesi (~4.022 vs ~4.100) bilinçli olarak yaklaşık eşit tutuldu ki model bir sınıfa
yanlı (biased) olmasın.

---

## 4. Model Mimarisi ve Eğitim

### 4.1 Mimari — Transfer Learning (Öğrenme Aktarımı)
Her iki model de **EfficientNet-B0** tabanlıdır (ImageNet üzerinde önceden eğitilmiş).

- **Backbone (özellik çıkarıcı) donduruldu** (`requires_grad = False`): ImageNet'ten gelen
  genel görsel özellikler korunur.
- Sadece sona eklenen **sınıflandırıcı katman** eğitildi (gate için ~328 bin parametre).
- Gate çıkışı 2 nöron (ikili), hastalık modeli çıkışı 5 nöron.

> **Neden transfer learning?** Sıfırdan eğitmek için milyonlarca görüntü ve büyük donanım
> gerekir. Önceden eğitilmiş ağın özelliklerini kullanıp sadece son katmanı eğiterek, az
> veriyle yüksek doğruluk elde ettik.

### 4.2 Eğitim Ayarları (`train_gate.py`)
| Parametre | Değer |
|---|---|
| Görüntü boyutu | 224 × 224 |
| Batch size | 32 |
| Epoch | 15 |
| Öğrenme oranı (LR) | 0.001 (Adam) |
| Scheduler | ReduceLROnPlateau (val acc düşünce LR yarıya) |
| Loss | CrossEntropyLoss |
| Veri bölünmesi | %70 eğitim / %15 doğrulama / %15 test |

**Veri artırma (Data Augmentation):** yatay/dikey çevirme, döndürme, renk oynama
(ColorJitter). Bu, modelin ezberlemesini (overfitting) önler ve genelleme yeteneğini artırır.

**Normalizasyon:** ImageNet ortalama/standart sapma değerleri kullanıldı (transfer learning
gereği).

---

## 5. Sonuçlar

### 5.1 Gate Modeli Başarımı (`models/results_gate.json`)
| Metrik | Değer |
|---|---|
| **Test Doğruluğu (Accuracy)** | **%99.92** |
| En iyi Doğrulama (Val) Doğruluğu | %99.92 |
| Eğitim süresi | ~14.8 dakika (GPU) |
| Pozitif örnek | 4.022 |
| Negatif örnek | 4.100 |

### 5.2 Uçtan Uca Doğrulama (`test_pipeline.py`)
45 görüntülük karışık testte **45/45 (%100)** doğru karar:

| Grup | Beklenen | Sonuç |
|---|---|---|
| 25 gerçek ceviz yaprağı (5 sınıftan) | GEÇ | ✔ Hepsi geçti, hastalık tespit edildi |
| 5 sentetik koyu/kahverengi doku | REDDET | ✔ Hepsi reddedildi (ceviz olasılığı %0.0) |
| 5 çiçek görüntüsü | REDDET | ✔ Reddedildi |
| 5 nesne (Imagenette) | REDDET | ✔ Reddedildi |
| 5 hayvan (Imagewoof) | REDDET | ✔ Reddedildi |

### 5.3 Canlı API Testi
| İstek | HTTP | Sonuç |
|---|---|---|
| Gerçek ceviz yaprağı | 200 | "Ceviz Yaprak Leke Hastalığı" %99.96 (gate %99.99) |
| Koyu/siyah doku | **422** | "Görüntüde ceviz yaprağı tespit edilemedi" |
| Çiçek | **422** | "Görüntüde ceviz yaprağı tespit edilemedi" |

---

## 6. Yazılım Tarafı — Neyi Nerede Değiştirdik?

### 6.1 Yeni Dosyalar
| Dosya | Görevi |
|---|---|
| `download_negatives.py` | Negatif veriyi indirir/üretir → `data/negative/` |
| `train_gate.py` | Gate modelini eğitir → `models/best_model_gate.pth` |
| `test_pipeline.py` | 2 aşamalı sistemi sunucusuz doğrular |
| `models/best_model_gate.pth` | Eğitilmiş gate modeli |
| `models/gate_class_names.json` | `["not_walnut_leaf", "walnut_leaf"]` |

### 6.2 Backend Değişikliği (`backend/main.py`)
`/predict` akışı artık şöyle:

1. Görüntü alınır, tensöre dönüştürülür.
2. **GATE modeli** çalışır → `walnut_leaf` olasılığı hesaplanır.
3. Olasılık `GATE_THRESHOLD` (%60) altındaysa → **HTTP 422**, hastalık modeli çalışmaz.
4. Aksi halde → **hastalık modeli** çalışır, eski davranış aynen sürer.
5. Yanıta iki yeni alan eklendi: `is_walnut_leaf`, `gate_confidence`.

### 6.3 Flutter (Mobil Uygulama)
**Hiç değişiklik gerekmedi.** Uygulama zaten `HTTP 422` yanıtını
"Ceviz yaprağı tespit edilemedi" mesajıyla gösteriyordu (`main.dart`). Gate reddi
otomatik olarak doğru mesaja yansıyor.

---

## 7. Olası Sunum Soruları ve Cevapları

**S: Neden güven eşiğini (threshold) yükseltmek yeterli olmadı?**
C: Model yanlış olduğunda da %99 emin olduğu için. Softmax ceviz dışı görüntüde de yüksek
olasılık üretiyordu; eşik yalnızca modelin kararsız olduğu durumları eler.

**S: Neden tek modele "ceviz değil" diye 6. sınıf eklemediniz?**
C: Mevcut hastalık modeli iyi çalışıyordu; yeniden eğitmek onu bozma riski taşırdı. Ayrı
gate modeli daha modüler, açıklanabilir ve bağımsız iyileştirilebilir.

**S: Gate modeli yanlışlıkla gerçek bir ceviz yaprağını reddederse?**
C: `GATE_THRESHOLD` ayarlanabilir. Testte gerçek yapraklar %73–%100 arası güven aldı; eşik
%60 olduğundan hepsi güvenle geçti. Gerekirse eşik düşürülebilir.

**S: Negatif veriyi nereden buldunuz, telifli mi?**
C: Açık akademik veri setleri (Imagenette, Oxford Flowers102, Imagewoof) + kendi ürettiğimiz
sentetik dokular. Hepsi araştırma amaçlı serbest.

**S: Sistem gerçek zamanlı mı, ne kadar yavaşladı?**
C: İki model de küçük (EfficientNet-B0, ~17 MB). Ekstra gecikme tek bir ileri-besleme
(forward pass) kadar; pratikte fark edilmez.

**S: %99.92 doğruluk fazla iyi değil mi, overfitting olabilir mi?**
C: İkili "ceviz yaprağı / değil" ayrımı görsel olarak kolay bir görevdir (yaprak dokusu çok
ayırt edici). Ayrıca test seti eğitimde hiç görülmeyen görüntülerden oluşuyor ve veri artırma
kullanıldı. Asıl zor görev (hangi hastalık) hâlâ ayrı modelde.

---

## 8. Tekrar Üretme (Reproducibility) Adımları

```bash
# 1) Negatif veriyi hazırla
python download_negatives.py

# 2) Gate modelini eğit
python train_gate.py

# 3) Modeli backend'e kopyala
copy models\best_model_gate.pth   backend\models\
copy models\gate_class_names.json backend\models\

# 4) Doğrula
python test_pipeline.py

# 5) Sunucuyu çalıştır
cd backend
uvicorn main:app --reload
```

---

## 9. Özet (Tek Cümle)

> *Kapalı-küme sınıflandırma probleminden kaynaklanan yanlış pozitifleri önlemek için,
> hastalık modelinin önüne, %99.92 doğrulukla "ceviz yaprağı mı değil mi" kararı veren
> ayrı bir gate modeli ekledik; böylece sistem artık ceviz dışı (özellikle koyu/kahverengi)
> görüntüleri güvenle reddediyor.*
