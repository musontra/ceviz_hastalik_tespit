# HASTALIK MODELİ (2. Aşama) — Derinlemesine Açıklama
### Kullanılan her kavram açıklamasıyla birlikte

> Not: CNN, evrişim, öznitelik, transfer öğrenme, epoch, batch, loss, optimizer gibi ortak
> kavramlar [GATE_DETAY.md] dosyasında ayrıntılı anlatıldı. Burada bunları kısa geçip, hastalık
> modeline **özel** konuları (çok-sınıflı sınıflandırma, üç mimarinin karşılaştırması) derinleştiriyorum.

---

## 1) Hastalık modeli ne yapar?
Gate'i geçen (yani "ceviz yaprağı" olduğu doğrulanan) bir görüntünün **hangi durumda** olduğuna
karar verir. **5 sınıf** vardır:

1. **Antraknoz** (fungal — kahverengi-siyah lekeler)
2. **Yaprak Leke / Blotch** (fungal — büyük kahverengi lekeler)
3. **Parmakçık Akarı / Gall Mite** (akar — tüylü urlar)
4. **Kurşun Deliği / Shot Hole** (fungal — delikli görünüm)
5. **Sağlıklı / Normal** (hastalık yok)

Çıktı olarak: hastalık adı + **güven yüzdesi** + açıklama + belirtiler + tedavi önerisi + şiddet.

---

## 2) Çok-sınıflı sınıflandırma (multi-class classification)

**İkili (binary) vs çok-sınıflı (multi-class):**
- Gate **ikili**ydi: 2 çıkış (ceviz / değil).
- Hastalık modeli **çok-sınıflı**: **5 çıkış**, her sınıf için bir olasılık.

**Softmax (5 çıkışlı):** Modelin 5 ham puanını, **toplamı %100 olan** 5 olasılığa çevirir.
Örneğin gerçek bir demoda:
```
Antraknoz %0.0 | Blotch %0.0 | Gall Mite %99.9 | Normal %0.0 | Shot hole %0.1
```
En yüksek olasılıklı sınıf **tahmin**dir (burada Gall Mite), o olasılık da **güven (confidence)**
değeridir (%99.9).

> 🎯 Hatırla: Softmax'in "toplamı %100" özelliği, 1. aşamada (gate yokken) **sorun** çıkarıyordu
> (ceviz-dışını da bir sınıfa dağıtmak zorundaydı). Gate sayesinde hastalık modeline artık
> yalnızca gerçek ceviz yaprakları geldiği için bu özellik artık güvenle çalışıyor.

---

## 3) Üç mimariyi neden ve nasıl karşılaştırdım?

"Hangi model bu iş için en iyisi?" sorusunu deneysel cevaplamak için **3 farklı CNN mimarisi**
eğittim ve **aynı koşullarda** (aynı veri, aynı ayarlar) kıyasladım. Üçü de farklı tasarım
felsefelerini temsil eder:

### a) MobileNetV2 — "hafiflik" felsefesi
- **Amaç:** Mobil cihazlarda çalışacak kadar **az parametre/az hesap**.
- **Anahtar kavram — Derinlemesine ayrılabilir evrişim (depthwise separable convolution):**
  Normal evrişimi iki ucuz adıma böler (önce her renk kanalını ayrı işler, sonra birleştirir).
  Böylece çok daha az işlemle benzer sonuç alır.
- **Inverted residual (ters artık) blok:** Bilgiyi önce genişletip sonra sıkıştıran verimli
  bir yapı.

### b) ResNet50 — "derinlik" felsefesi
- **Amaç:** Çok **derin** (50 katmanlı) bir ağ ile güçlü öğrenme.
- **Anahtar kavram — Artık bağlantı (residual / skip connection):** Bir katmanın girişini,
  birkaç katman sonrasına **kestirmeden (atlayarak)** ekleyen bağlantı.
- **Çözdüğü problem — Gradyan kaybolması (vanishing gradient):** Çok derin ağlarda, öğrenme
  sinyali (gradyan) geriye yayılırken küçülerek kaybolur ve ilk katmanlar öğrenemez. Artık
  bağlantılar sinyale "kısayol" sağlayarak bunu engeller → derin ağ eğitilebilir hâle gelir.

### c) EfficientNet-B0 — "denge/verimlilik" felsefesi (SEÇTİĞİM)
- **Amaç:** Az parametreyle **yüksek doğruluk** — verimlilik.
- **Anahtar kavram — Bileşik ölçekleme (compound scaling):** Bir ağı büyütmenin üç yolu vardır:
  daha **derin** (çok katman), daha **geniş** (çok kanal), daha yüksek **çözünürlük** (büyük
  giriş). EfficientNet bu üçünü **dengeli ve birlikte** ölçekler (tek birini abartmaz). Bu
  dengeli büyütme, aynı hesap bütçesiyle daha iyi sonuç verir.

> 🎯 Üç model = üç farklı tasarım fikri. Birini körlemesine seçmek yerine **kanıta dayalı**
> olarak en iyisini belirledim. Jüri "neden EfficientNet?" derse cevabın: *"Tahmin değil,
> karşılaştırma sonucu seçtim."*

---

## 4) Mimarinin ortak iskeleti (transfer öğrenme — kısa)

Üç modelin de **gövdesi (öznitelik çıkarıcı) donduruldu** (ImageNet'te öğrenilmiş genel görsel
bilgi korunur), sadece **sona eklediğim sınıflandırıcı kafa** eğitildi. EfficientNet-B0 için bu
kafa şu katmanlardan oluşur:

```
Dropout(0.3) → Linear(→256) → ReLU → Dropout(0.2) → Linear(256→5)
```

- **Linear (tam bağlı katman):** Girdileri ağırlıklarla çarpıp toplayan klasik katman; burada
  öznitelikleri 5 sınıfa indirger.
- **ReLU (aktivasyon fonksiyonu):** Negatif değerleri sıfırlayıp pozitifleri geçiren basit
  fonksiyon; ağa **doğrusal olmayanlık** kazandırır (karmaşık örüntüleri öğrenebilmesi için).
- **Dropout:** Eğitimde rastgele bazı nöronları geçici kapatma. **Amaç:** Modelin belirli
  nöronlara aşırı bağımlı olup **ezber yapmasını (overfitting)** önlemek. 0.3 = %30'unu kapat.
- **Son katman 5 nöron** = 5 sınıf (gate'te 2 nöron olduğunu hatırla; tek fark bu).

---

## 5) Veri ve sınıf dengesizliği (class imbalance)

Veri: **5.030** görüntü (4.022 eğitim / 1.008 test), 5 sınıf.

**Sınıf dengesizliği (class imbalance):** Sınıfların örnek sayısının eşit olmaması. Bende en
kalabalık sınıf (Blotch, 1.354) ile en az olan (Gall Mite, 392) arasında ~3,5 kat fark vardı.
- **Neden sorun?** Model, çok örnekli sınıfa **yanlı (biased)** olabilir; az örnekli sınıfı
  daha kötü tanır.
- **Nasıl ele aldım?** **Veri çoğaltma (augmentation)** — eğitim görüntülerini rastgele
  çevirme/döndürme/renk oynama ile çeşitlendirdim. Bu, az örnekli sınıfların etkisini artırır
  ve genellemeyi iyileştirir.

---

## 6) Eğitim ayarları (hastalık modeline özel noktalar)

| Ayar | Değer | Açıklama |
|---|---|---|
| Epoch | 25 | Tüm verinin modelden 25 kez geçmesi (gate'te 15'ti; bu daha zor görev) |
| Batch size | 32 | Her adımda 32 görüntü |
| Optimizer | Adam | Ağırlık güncelleme algoritması |
| Öğrenme oranı | 0,001 | Başlangıç adım büyüklüğü |
| **Scheduler** | ReduceLROnPlateau | 👇 |
| En iyi model kaydı | val acc'a göre | 👇 |

**Öğrenme oranı zamanlayıcısı (scheduler — ReduceLROnPlateau):** Doğrulama doğruluğu birkaç
epoch **iyileşmezse**, öğrenme oranını yarıya düşürür. **Mantık:** Başta büyük adımlarla hızlı
öğren, sona doğru küçük adımlarla ince ayar yap (hedefin etrafında dönüp durmamak için).

**En iyi modeli kaydetme (checkpointing):** Her epoch sonunda doğrulama doğruluğuna bakıp, **en
yüksek** olanı diske kaydettim. Son epoch her zaman en iyisi olmayabilir; böylece en iyi anı
yakalarım.

---

## 7) Sonuçlar ve neden EfficientNet-B0?

| Model | Test Doğruluğu | Eğitim Süresi |
|---|---|---|
| MobileNetV2 | %98,41 | ~25 dk |
| ResNet50 | %97,22 | ~17,5 dk |
| **EfficientNet-B0** | **%99,31** | **~17 dk** |

**Karar:** EfficientNet-B0 hem **en yüksek doğruluğu** hem de **en kısa süreye yakın** eğitimi
sundu — yani en iyi **doğruluk/maliyet dengesi**. Bu yüzden onu seçtim.

> 🎯 İlginç nokta: MobileNetV2 "hafif" bir model olmasına rağmen en **uzun** eğitim süresini
> aldı ve doğrulukta ikinci kaldı; ResNet50 daha derin/ağır olduğu hâlde bu veri setinde en
> düşük doğruluğu verdi. Yani "daha büyük/derin = daha iyi" şart değil — **veriye uygun, dengeli
> mimari** kazandı (EfficientNet'in felsefesini doğrular).

---

## 8) Metrikler (kavram)

**Doğruluk (accuracy):** Doğru tahmin / toplam tahmin. %99,31 = test setindeki her 100
görüntünün ~99'unu doğru sınıfladı.

**Doğrulama (validation) vs Test:** Validation eğitim sırasında "ayar/kontrol" için; Test en
sonda, hiç dokunulmamış veriyle **gerçek başarı** için. İkisinin yakın olması (Val %99,00 –
Test %99,31) → **ezber yok, genelleme sağlam.**

**Güven (confidence):** Modelin tahminine verdiği olasılık (Softmax çıkışının en yükseği).

---

## 9) Çıkış: sadece sınıf değil, bilgi de
Model bir sınıf tahmin ettiğinde, arka uçta (backend) o sınıfa karşılık gelen **hazır bilgi**
de döndürülür: hastalığın açıklaması, belirtileri, **tedavi önerileri** ve **şiddet** düzeyi.
Bu bilgiler modelden değil, uzman bilgisine dayalı bir sözlükten gelir; modelin işi doğru sınıfı
bulmaktır.

---

## 10) Tek paragraflık özet (ezber)
"İkinci aşama, gate'i geçen ceviz yapraklarını **5 sınıfa** (4 hastalık + sağlıklı) ayıran
**çok-sınıflı** bir EfficientNet-B0 modelidir. Üç mimariyi (MobileNetV2, ResNet50, EfficientNet-B0)
aynı koşullarda **transfer öğrenme** ile eğitip kıyasladım; EfficientNet-B0 **%99,31** test
doğruluğu ve iyi hız dengesiyle kazandı. Donmuş gövde + 5-çıkışlı sınıflandırıcı kafa
kullandım; sınıf dengesizliğini **veri çoğaltma** ile, aşırı öğrenmeyi **dropout** ile, ince
ayarı **öğrenme oranı zamanlayıcısı** ile yönettim. Val ve Test doğruluğunun yakınlığı
genellemenin sağlam olduğunu gösterir."
