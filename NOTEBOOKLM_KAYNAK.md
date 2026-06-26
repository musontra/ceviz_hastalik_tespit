# Bitirme Projesi — Tek Kaynak Belgesi (NotebookLM için)
### Derin Öğrenme ile İki Aşamalı Ceviz Yaprağı Hastalığı Tespiti
**Öğrenci:** Mert Ali KELEŞ · **Danışman:** Dr. Öğr. Üyesi Alper Talha KARADENİZ
**Bölüm:** Yazılım Mühendisliği · **Samsun Üniversitesi, Mühendislik Fakültesi — Haziran 2026**

> Bu belge, projenin tüm hikâyesini (problem → çözüm → yöntem → sonuç → ürün → demo → sorular)
> içerir. NotebookLM'e kaynak olarak yüklenip sunum/çalışma materyali üretmek için hazırlanmıştır.

---

## 1. PROJENİN AMACI
Ceviz yaprağı fotoğrafından hastalık tespiti yapan, derin öğrenme tabanlı ve mobil cihazdan
kullanılabilen bir sistem geliştirmek. Hedef: Üreticinin telefonuyla fotoğraf çekip anında ön
tanı (hastalık türü + tedavi önerisi) almasını sağlamak.

Tespit edilen 5 durum: Antraknoz, Yaprak Leke (Blotch), Parmakçık Akarı (Gall Mite),
Kurşun Deliği (Shot Hole), Sağlıklı (Normal).

---

## 2. KARŞILAŞILAN TEMEL PROBLEM (projenin can alıcı noktası)
Tek modelle kurulan ilk sistemde kritik bir sorun çıktı: Sisteme ceviz yaprağı **olmayan** bir
fotoğraf (özellikle kahverengi-siyah tonlu herhangi bir görüntü) verildiğinde, model bunu yine
**yüksek güvenle "hastalıklı ceviz"** diye sınıflıyordu.

**Nedeni — Kapalı küme (closed-set) + Softmax:**
- Sınıflandırma modelinin çıkışındaki **Softmax** fonksiyonu, toplamı %100 olan olasılıklar
  üretir. Yani model, ne verirsen ver, olasılığı bildiği 5 sınıfa **dağıtmak zorundadır**;
  "bunların hiçbiri değil" diyemez.
- Ceviz hastalıkları renk olarak kahverengi-siyah olduğundan, benzer renkli ilgisiz görüntüler
  bir hastalığa benzetiliyordu.
- **Güven eşiği** koymak da çözmedi, çünkü model **yanlış olduğunda bile %99 emindi**.
- Bu tür "alakasız" girdilere **dağılım dışı (out-of-distribution, OOD)** örnek denir.

Tek cümle: *"Model eğitimde hiç ceviz-dışı örnek görmediği için ceviz-dışını reddetmeyi
öğrenemez; en çok benzettiği sınıfa yüksek güvenle atar."*

---

## 3. ÇÖZÜM: İKİ AŞAMALI MİMARİ
Görevi tek modele yüklemek yerine iki uzman modele böldüm:

```
Görüntü
  → 1. AŞAMA: GATE modeli — "Bu bir ceviz yaprağı mı?"
        → ceviz değil  → REDDET (HTTP 422)
        → ceviz yaprağı → devam
  → 2. AŞAMA: HASTALIK modeli — "Hangi hastalık / sağlıklı mı?"
        → Sonuç (HTTP 200): hastalık + güven + tedavi
```

**Neden ayrı model (tek modele 6. sınıf eklemek yerine)?** Daha modüler ve açıklanabilir; iyi
çalışan hastalık modelini yeniden eğitip bozma riski yok; gate bağımsız iyileştirilebilir.

---

## 4. BİRİNCİ MODEL — GATE (ceviz yaprağı mı?)

**Görevi:** İkili (binary) sınıflandırma — sadece 2 çıkış: `walnut_leaf` / `not_walnut_leaf`.

**Mimari:** EfficientNet-B0 + transfer öğrenme (ImageNet'te eğitilmiş gövde **donduruldu**,
sadece sona eklenen **2-çıkışlı sınıflandırıcı kafa** eğitildi).

**Eğitim verisi (toplam 8.122 görüntü):**
- Pozitif (walnut_leaf): **4.022** (mevcut tüm ceviz yaprakları)
- Negatif (not_walnut_leaf): **4.100**, dört kaynaktan:
  - **Imagenette** (günlük nesneler) — ImageNet alt kümesi
  - **Oxford Flowers-102** (çiçek/bitki) — "her yeşil bitkiyi ceviz sanma"
  - **Imagewoof** (hayvan/kürk) — kahverengi-siyah doku çeşitliliği
  - **Sentetik koyu dokular** (kendi ürettiğim ~500 görüntü) — asıl hata senaryosuna panzehir
- Pozitif ≈ Negatif tutuldu (model yanlı olmasın diye).

**Negatif verinin akademik karşılığı:** Flowers-102 hakemli akademik makaledir
(Nilsback & Zisserman, 2008); Imagenette/Imagewoof ImageNet (Deng et al. 2009) alt kümeleridir.
Sentetik veri üretmek meşrudur çünkü: (1) hedefli/gerekçeli, (2) yalnızca "ceviz değil" etiketi
doğru olduğundan dürüst, (3) şeffaf ve tekrar üretilebilir. Bu yaklaşımın literatürdeki adı
**"outlier exposure"dır** (Hendrycks et al., 2019). Sahte hastalık verisi veya sahte sonuç
üretilmedi.

**Eğitim ayarları:** 224×224 giriş, batch 32, 15 epoch, Adam (lr 0,001), Cross-Entropy kaybı,
ReduceLROnPlateau, %70/15/15 bölme, veri çoğaltma. Araç: PyTorch, CUDA GPU.

**Karar mekanizması:** Çıkışta "ceviz" olasılığı **%60 eşiğinin** altındaysa görüntü reddedilir.

**SONUÇ:** Test doğruluğu **%99,92** · Val %99,92 · ~14,8 dk eğitim. İlk epoch'ta bile val
%99,84. Val ≈ Test → ezber yok.

---

## 5. İKİNCİ MODEL — HASTALIK (hangi hastalık?)

**Görevi:** Çok-sınıflı (multi-class) sınıflandırma — 5 çıkış (4 hastalık + sağlıklı).
Softmax 5 sınıfa olasılık dağıtır, en yüksek olan tahmindir.

**Üç mimari karşılaştırıldı (aynı koşullarda, transfer öğrenme):**
| Model | Tasarım felsefesi | Test Doğruluğu | Süre |
|---|---|---|---|
| MobileNetV2 | hafiflik (derinlemesine ayrılabilir evrişim) | %98,41 | ~25 dk |
| ResNet50 | derinlik (artık/skip bağlantı) | %97,22 | ~17,5 dk |
| **EfficientNet-B0 (seçildi)** | denge (bileşik ölçekleme) | **%99,31** | ~17 dk |

**Neden EfficientNet-B0?** En yüksek doğruluk + iyi hız dengesi. Önemli içgörü: en derin model
(ResNet50) en iyisi değil → "daha büyük/derin ≠ daha iyi; veriye uygun **dengeli** mimari
kazandı." Seçim tahminle değil, **deneysel kıyaslama** ile yapıldı.

**Sınıflandırıcı kafa:** `Dropout(0.3) → Linear(1280→256) → ReLU → Dropout(0.2) → Linear(256→5)`.
- Linear = ağırlıklı toplama; ReLU = doğrusal-olmayanlık (karmaşık örüntü öğrenebilmek için);
  Dropout = rastgele nöron kapatıp ezberi (overfitting) önleme. Gate'ten tek fark: son katman 5
  nöron (gate'te 2).

**Sınıf dengesizliği:** En çok (Blotch 1.354) ile en az (Gall Mite 392) arası ~3,5 kat fark.
**Veri çoğaltma** ile dengelendi. Dengesizlik doğruluğu yanıltabilir (accuracy paradox) ama
Val ≈ Test çıkması genellemenin sağlam olduğunu gösterir.

**Eğitim ayarları:** 224×224, batch 32, **25 epoch**, Adam (lr 0,001), Cross-Entropy,
ReduceLROnPlateau (doğruluk durunca öğrenme oranını yarıya düşürür), en iyi epoch kaydedilir
(checkpointing).

**Veri:** Toplam **5.030** görüntü (4.022 eğitim / 1.008 test), 5 sınıf.

---

## 6. ÜRÜN — MOBİL UYGULAMA & DAĞITIM

**Önemli:** Model **telefonda değil, sunucuda** çalışır → **istemci-sunucu** mimarisi.
Telefon yalnızca fotoğraf çekip sonucu gösteren ince bir istemcidir.

Sırasıyla:
1. **Backend (FastAPI):** İki modeli `/predict` ve `/health` uç noktalarıyla API'ye sardım.
   `/predict` önce gate'i, geçerse hastalık modelini çalıştırır. Ceviz değilse HTTP **422**,
   doğruysa HTTP **200 + JSON** (hastalık, güven, belirti, tedavi).
2. **Dağıtım (Render):** Kodu GitHub'a push → Render otomatik yayına aldı. Sabit adres:
   `walnut-disease-api.onrender.com`. (Gate'li sürüm push'lanıp `gate_enabled:true` doğrulandı.)
3. **Mobil uygulama (Flutter):** Çapraz platform; kameradan fotoğraf → API'ye gönder → sonucu
   göster; 422 gelirse "Ceviz yaprağı tespit edilemedi" uyarısı.
4. **APK:** `flutter build apk --release` → kurulabilir dosya (~42 MB), telefona kuruldu.

**Kurulumda çözülen 2 sorun:**
- **İnternet izni:** Flutter, INTERNET iznini sadece debug'a otomatik ekler; release APK'da
  AndroidManifest.xml'de yoktu → uygulama bağlanamadı. İzin eklenip yeniden derlendi.
- **Soğuk başlangıç (cold start):** Render ücretsiz katman uykudan ~80 sn'de uyanır; uygulama
  timeout'u 60 sn'ydi → ilk istek hata veriyordu. 60 → 120 sn yapıldı.

---

## 7. GENEL SONUÇLAR (kanıt)
- Hastalık modeli: **%99,31** test doğruluğu (EfficientNet-B0).
- Gate modeli: **%99,92** test doğruluğu.
- **Uçtan uca test: 45/45 doğru** — 25 gerçek ceviz yaprağı kabul edildi; 20 ceviz-dışı görüntü
  (çiçek, nesne, hayvan, sentetik koyu doku) %0'a yakın olasılıkla reddedildi.
- Canlı demo: gerçek hastalıklı yaprak → "Parmakçık Akarı %99.9"; kahverengi/ahşap zeminli
  ceviz-dışı görüntü → reddedildi. → Asıl katkı (yanlış pozitiflerin önlenmesi) kanıtlandı.

---

## 8. GELECEK ÇALIŞMALAR
- Veri setini büyütmek (özellikle az örnekli Gall Mite).
- Hastalık şiddeti tahmini eklemek.
- Modeli TensorFlow Lite/ONNX'e çevirip **cihaz-üstü (internetsiz)** çalıştırmak.
- Grad-CAM ile açıklanabilirlik (model nereye bakıyor?).

---

## 9. OLASI JÜRİ SORULARI VE CEVAPLARI
- **Güven eşiği neden yetmedi?** Model yanlışken de %99 emindi; eşik sadece kararsızlığı eler.
- **Gate gerçek yaprağı reddederse?** %60 eşiği ayarlanabilir; testte gerçek yapraklar %73–100
  güven aldı, hepsi geçti.
- **Sentetik veriyi kafanıza göre mi ürettiniz?** Hayır; 3 akademik set + hedefli sentetik
  negatif. Yalnızca "ceviz değil" etiketi (doğru). Sahte sonuç/hastalık üretilmedi (outlier
  exposure).
- **%99,92 overfitting mi?** Hayır; "ceviz mi değil" kolay görev; Val≈Test; veri çoğaltma var.
- **Model telefonda mı çalışıyor?** Hayır, sunucuda; telefon ince istemci. Cihaz-üstü gelecek
  çalışma.
- **Neden 3 model eğittin?** Mimari seçimini deneysel/kanıta dayalı yapmak için.
- **Neden EfficientNet?** En iyi doğruluk/maliyet dengesi; en derin model en iyisi olmadı.

---

## 10. TEK PARAGRAFLIK ÖZET
"Ceviz yaprağı hastalıklarını tespit eden derin öğrenme sistemi geliştirdim. Tek modelin,
ceviz-dışı (özellikle koyu) görüntüleri yüksek güvenle 'hastalıklı' sayması sorununu —ki bunun
nedeni Softmax'in kapalı-küme doğasıdır— önüne bir **gate (ceviz mi?) modeli** koyarak çözdüm.
Gate %99,92, hastalık modeli (EfficientNet-B0) %99,31 doğruluk verdi; uçtan uca test 45/45.
Sistemi FastAPI + Render + Flutter ile mobil bir uygulamaya dönüştürdüm."
