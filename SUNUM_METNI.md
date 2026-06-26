# Bitirme Projesi Sunum Metni
### Derin Öğrenme ile İki Aşamalı Ceviz Yaprağı Hastalığı Tespiti
**Mert Ali KELEŞ — Danışman: Dr. Öğr. Üyesi Alper Talha KARADENİZ**

> 🎯 = Jüri buradan soru sorar, mutlaka hakim ol.
> ⏱ Toplam hedef: ~10–12 dakika konuşma + demo.

---

## 1) Açılış (30 sn)
"Merhaba, ben Mert Ali Keleş. Bitirme projem, ceviz yaprağı görüntülerinden hastalık tespiti
yapan, derin öğrenme tabanlı ve mobil cihazdan kullanılabilen iki aşamalı bir sistem.
Danışmanım Dr. Öğr. Üyesi Alper Talha Karadeniz. Önce problemi, sonra çözümü, kullandığım
yöntemleri ve sonuçları anlatacağım; sonunda da uygulamayı canlı göstereceğim."

---

## 2) Problem ve Motivasyon (1.5 dk)
"Ceviz yetiştiriciliğinde antraknoz, yaprak leke, kurşun deliği, parmakçık akarı gibi yaprak
hastalıkları verim kaybına yol açıyor. Erken teşhis önemli ama uzman gerektiriyor. Amacım,
üreticinin telefonuyla fotoğraf çekip anında ön tanı alabileceği bir sistem geliştirmekti."

"Projeyi tek modelle kurduğumda **kritik bir sorunla** karşılaştım: Sisteme ceviz yaprağı
**olmayan** bir fotoğraf — örneğin kahverengi-siyah tonlu herhangi bir görüntü — verdiğimde,
model bunu yine yüksek güvenle 'hastalıklı ceviz' diye sınıflıyordu."

🎯 **Hakim ol — Sorunun teknik adı ve nedeni:**
- Buna **"kapalı küme (closed-set) sınıflandırma"** problemi denir.
- Sebep **Softmax**: Softmax, çıkışta toplamı %100 olan olasılıklar üretir. Yani model, ne
  verirsen ver, olasılığı **bildiği 5 sınıfa dağıtmak zorundadır**; "bunların hiçbiri değil"
  diyemez.
- Ceviz hastalıkları kahverengi-siyah ağırlıklı olduğu için, benzer renkli her görüntü bir
  hastalığa benzetiliyordu.
- **Tek cümle:** *"Model eğitimde hiç ceviz-dışı örnek görmediği için ceviz-dışını reddetmeyi
  öğrenemez; en çok benzettiği sınıfa yüksek güvenle atar."*

"Güven eşiği koymayı da denedim ama işe yaramadı, çünkü model **yanlış olduğunda bile %99
emindi**."

---

## 3) Çözüm: İki Aşamalı Mimari (2 dk)
"Çözümüm, tek modele her şeyi yaptırmak yerine görevi iki uzman modele bölmek oldu."

(Şekil 2 — akış şemasını göster)

- **1. Aşama – GATE (kapı) modeli:** İkili bir sınıflandırıcı. Tek sorusu var: *"Bu bir ceviz
  yaprağı mı?"* (walnut_leaf / not_walnut_leaf). 'Ceviz yaprağı' olasılığı **%60 eşiğinin**
  altındaysa görüntü **reddediliyor** ve hastalık modeli hiç çalışmıyor.
- **2. Aşama – Hastalık modeli:** Sadece gate'i geçen görüntüler buraya gelir; 5 sınıfa göre
  hastalık tespiti yapılır. Bu model değişmedi, sadece önüne bir filtre koydum.

🎯 **Hakim ol — Neden ayrı model, neden tek modele 6. sınıf eklemedim?**
- Ayrı gate modeli daha **modüler ve açıklanabilir**; iyi çalışan hastalık modelini yeniden
  eğitip bozma riski yok. Gate'i bağımsız iyileştirebilirim.

---

## 4) Veri Seti (1.5 dk)
"İki ayrı veri kümem var: hastalık modeli için ve gate için."

**Hastalık verisi:** 5 sınıf, toplam **5.030 görüntü** (4.022 eğitim / 1.008 test).
- Sınıflar: Antraknoz, Yaprak Leke (Blotch), Parmakçık Akarı, Kurşun Deliği, Sağlıklı.
- Sınıflar dengesizdi; bunu **veri çoğaltma** (döndürme, çevirme, renk oynama) ile dengeledim.

**Gate verisi:** Pozitif = 4.022 ceviz yaprağı (mevcut tüm sınıflar). Negatif = **4.100**
ceviz-dışı görüntü, 4 kaynaktan:
- Imagenette (nesneler), Flowers-102 (çiçekler), Imagewoof (hayvanlar) ve
- **kendi ürettiğim koyu kahverengi/siyah sentetik dokular** — tam da hata senaryosuna karşı.

🎯 **Hakim ol — Negatif veri neden çeşitli ve neden sentetik doku?**
- Model "ceviz değil"i genellesin diye çeşitlilik şart. Sentetik koyu dokuları özellikle
  ekledim çünkü asıl sorun kahverengi/siyah görüntülerdi; böylece model "koyu renk ≠ hastalık"
  ilişkisini doğrudan öğrendi.
- Pozitif ≈ Negatif (4.022 ≈ 4.100) tuttum ki model bir tarafa yanlı olmasın.

---

## 5) Yöntem: Model Mimarisi ve Eğitim (2 dk)
"Üç farklı evrişimli sinir ağı mimarisini karşılaştırdım: MobileNetV2, ResNet50 ve
EfficientNet-B0. Hepsinde **transfer öğrenme** kullandım."

🎯 **Hakim ol — Transfer öğrenme nedir, neden?**
- ImageNet'te (milyonlarca görüntü) önceden eğitilmiş ağın öğrendiği genel görsel özellikleri
  (kenar, doku, şekil) alıp kendi problemime aktardım.
- Ağın **özellik çıkarıcı katmanlarını dondurdum** (ağırlıkları sabit), sadece **sona eklediğim
  sınıflandırıcı katmanı** eğittim.
- Neden: Sıfırdan eğitmek çok veri ve donanım ister. Bu sayede az veriyle yüksek doğruluk aldım.

🎯 **Hakim ol — Temel eğitim ayarları (sorabilirler):**
- Giriş 224×224, optimizer **Adam**, kayıp **Cross-Entropy**, ImageNet normalizasyonu.
- Aşırı öğrenmeyi (overfitting) **dropout + veri çoğaltma** ile engelledim; eğitim/doğrulama
  eğrileri birbirine yakın seyretti (Şekil 3).

---

## 6) Sonuçlar (2 dk)

**Model karşılaştırması (Tablo 2):**
| Model | Test Doğruluğu |
|---|---|
| MobileNetV2 | %98,41 |
| ResNet50 | %97,22 |
| **EfficientNet-B0 (seçtiğim)** | **%99,31** |

"En yüksek doğruluğu ve görece kısa eğitim süresini birlikte sunduğu için **EfficientNet-B0**'ı
seçtim."

🎯 **Hakim ol — Neden EfficientNet-B0?**
- Bileşik ölçekleme (compound scaling) sayesinde **daha az parametreyle daha yüksek doğruluk**.

**Gate modeli sonucu:** Test doğruluğu **%99,92**.

🎯 **Hakim ol — "%99,92 çok yüksek, overfitting değil mi?"**
- Hayır. "Ceviz yaprağı / değil" ayrımı görsel olarak **kolay** bir görev (yaprak dokusu çok
  ayırt edici). Asıl zor görev olan hangi hastalık olduğu hâlâ ayrı modelde. Ayrıca test seti
  eğitimde görülmeyen görüntülerden oluşuyor ve veri çoğaltma kullandım.

**Uçtan uca test:** 25 gerçek ceviz + 20 ceviz-dışı görüntüde **45/45 doğru karar** (Tablo 5).
Tüm koyu/kahverengi dokular %0'a yakın olasılıkla reddedildi.

---

## 7) Sistem ve Canlı Demo (2 dk)
"Sistemi son kullanıcıya ulaştırmak için: Python + **FastAPI** ile bir sunucu (API) yazdım,
**Render**'a dağıttım; arayüz için **Flutter** ile bir mobil uygulama geliştirdim."

🎯 **Hakim ol — Akış (Şekil 1):**
Telefon → fotoğraf → API → **önce gate** → ceviz değilse reddet (HTTP 422), ceviz ise →
hastalık modeli → sonuç + tedavi önerisi (HTTP 200).

**DEMO (canlı göster):**
1. *(Önce sunucuyu uyandır: tarayıcıda /health açıp beklemiştim.)*
2. **Gerçek hastalıklı yaprak** çek → "Parmakçık Akarı %99.9" + belirtiler + tedavi.
3. **Ceviz dışı bir şey** (masa/zemin) çek → **"Ceviz yaprağı tespit edilemedi"**.
   → "İşte projenin asıl katkısı bu: koyu/kahverengi bir görüntüyü artık güvenle reddediyor."

---

## 8) Kapanış (30 sn)
"Özetle: Tek modelin yol açtığı yanlış pozitif sorununu, önüne bir doğrulama (gate) modeli
ekleyerek çözdüm. Sistem hem hastalığı %99 doğrulukla tespit ediyor hem de ceviz-dışı
görüntüleri reddedebiliyor; üstelik mobil uygulamadan kullanılabiliyor. Gelecekte hastalık
şiddeti tahmini ve cihaz-üstü (internetsiz) çalışma eklenebilir. Teşekkürler, sorularınızı
alabilirim."

---

## 9) JÜRİ SORULARI — Hazır Cevaplar 🎯

**S: Neden güven eşiği yetmedi?**
C: Model yanlışken de %99 emindi; eşik sadece kararsız olduğu durumları eler, burada model emin
ama yanlıştı.

**S: Gate gerçek bir yaprağı yanlışlıkla reddederse?**
C: %60 eşiği ayarlanabilir. Testte gerçek yapraklar %73–100 güven aldı, hepsi geçti. Gerekirse
eşiği düşürürüm.

**S: Negatif veriyi nereden buldun, telifli mi?**
C: Açık akademik setler (Imagenette, Oxford Flowers-102, Imagewoof) + kendi ürettiğim sentetik
dokular. Hepsi araştırma amaçlı serbest.

**S: Sistem yavaşladı mı (iki model)?**
C: İki model de hafif (EfficientNet-B0). Ek gecikme tek bir ileri-besleme kadar, pratikte fark
edilmez.

**S: Veri dengesizliğini nasıl ele aldın?**
C: Veri çoğaltma ile; ayrıca metrik olarak ayrı test setinde değerlendirdim.

**S: Neden bu 5 hastalık / bu mimari?**
C: Ceviz yapraklarında en yaygın görülenler bunlar. Mimaride üç modeli kıyasladım,
EfficientNet-B0 en iyi doğruluk/maliyet dengesini verdi.

**S: Modeli mobile gömecek misin?**
C: Şu an sunucuda çalışıyor. İleride TensorFlow Lite/ONNX'e dönüştürüp internetsiz, cihaz-üstü
çalıştırmak gelecek çalışma.

---

## 10) Son 60 Saniyelik Ezber (sahneye çıkmadan)
1. Problem: closed-set + Softmax → ceviz-dışı koyu görüntüleri yüksek güvenle "hasta" diyordu.
2. Çözüm: 2 aşamalı → önce gate (ceviz mi?), sonra hastalık.
3. Veri: 5.030 hastalık görüntüsü; gate için 4.022 pozitif + 4.100 negatif (sentetik koyu dahil).
4. Yöntem: transfer öğrenme, 3 model kıyas → EfficientNet-B0 %99,31; gate %99,92.
5. Kanıt: uçtan uca 45/45; demoda kahverengi görüntü reddediliyor.
6. Ürün: FastAPI + Render + Flutter.
