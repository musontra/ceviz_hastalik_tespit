# GATE (1. Aşama) — Derinlemesine Açıklama
### Kullanılan her kavram açıklamasıyla birlikte

---

## 0) Gate nedir? (Benzetme)
"Gate" İngilizce **kapı/turnike** demek. Bir konsere giriş turnikesi gibi düşün:
turnike, içeri girmeden önce **"elinde geçerli bilet var mı?"** diye bakar. Bileti olmayanı
içeri **almaz**. Benim sistemimde gate modeli de hastalık modeline (konsere) girmeden önce
**"bu gerçekten bir ceviz yaprağı mı?"** diye bakar. Ceviz değilse içeri almaz, reddeder.

Yani gate, asıl modelin önüne koyduğum bir **filtre / bekçi** modelidir.

---

## 1) Neden gate'e ihtiyaç var? (Kavram: Kapalı küme — closed-set)

**Sınıflandırma (classification):** Bir görüntüyü önceden belirlenmiş kategorilerden birine
atama işlemi. Benim hastalık modelim 5 kategori biliyor: Antraknoz, Yaprak Leke, Parmakçık
Akarı, Kurşun Deliği, Sağlıklı.

**Kapalı küme (closed-set) varsayımı:** Model **sadece** bu 5 sınıfı bilir ve gelen her
görüntünün **mutlaka** bu 5'ten biri olduğunu varsayar. "Bunların hiçbiri değil" seçeneği
yoktur.

**Softmax (kavram):** Sınıflandırma modelinin çıkışında kullanılan matematiksel fonksiyon.
Modelin ham puanlarını, **toplamı 1 (yani %100) olan olasılıklara** çevirir. Örneğin
[0.02, 0.96, 0.0, 0.0, 0.02] gibi. Dikkat: toplam her zaman %100. Yani model, ne verirsen ver,
olasılığı bildiği sınıflara **paylaştırmak zorunda**.

👉 **Sonuç:** Ceviz yaprağı olmayan, kahverengi-siyah bir fotoğraf verince model bunu
reddedemiyor; en çok benzettiği hastalığa %99 gibi yüksek bir olasılık veriyordu. İşte gate'i
bu yüzden ekledim: modele **dışarıdan** "bu ceviz değil" kararını verecek bir mekanizma.

> **Dağılım dışı (out-of-distribution / OOD) örnek:** Modelin eğitildiği verilere
> benzemeyen, "alakasız" girdi. Ceviz-dışı fotoğraflar OOD örneklerdir. Standart modeller OOD
> örneklerde de yüksek güven üretebildiği için tehlikelidir.

---

## 2) Gate ne yapar? (Kavram: İkili sınıflandırma — binary classification)

Hastalık modeli **5 sınıflı**dır. Gate ise **ikili (binary)** bir sınıflandırıcıdır — yani
sadece **2 olası çıktısı** vardır:

- `walnut_leaf` → ceviz yaprağı
- `not_walnut_leaf` → ceviz yaprağı değil

Gate'in tek görevi şu soruya cevap vermek: **"Bu görüntü ceviz yaprağı mı, değil mi?"**
Hastalığın ne olduğuyla ilgilenmez; o işi 2. aşamaya bırakır. Görevi tek ve basit tuttuğum
için çok yüksek doğrulukla çalışıyor (%99,92).

---

## 3) Gate'in iç yapısı (Kavramlar: CNN, öznitelik, transfer öğrenme, dondurma)

Gate de hastalık modeliyle **aynı tip yapay sinir ağını** kullanır: **EfficientNet-B0**.

**Yapay sinir ağı (neural network):** Beyindeki nöronlardan esinlenen, katmanlardan oluşan,
veriden örüntü öğrenen bir matematiksel model.

**Evrişimli sinir ağı (CNN — Convolutional Neural Network):** Görüntü işlemek için
tasarlanmış sinir ağı türü. **Evrişim (convolution)** denen işlemle görüntüde küçük pencereler
gezdirerek desen yakalar.

**Öznitelik (feature):** Modelin görüntüden çıkardığı anlamlı bilgi. İlk katmanlar basit
öznitelikler (kenar, renk, doku) öğrenir; derin katmanlar bunları birleştirip karmaşık
öznitelikler (yaprak damarı, yaprak şekli) öğrenir.

**EfficientNet-B0:** Az parametreyle yüksek doğruluk veren, verimli bir CNN mimarisi.
"Bileşik ölçekleme (compound scaling)" yöntemiyle ağın derinlik/genişlik/çözünürlüğünü dengeli
büyütür. "B0" en küçük (en hafif) versiyonudur — mobil/sunucu için uygun.

**Transfer öğrenme (transfer learning):** Sıfırdan eğitmek yerine, **ImageNet** adlı dev veri
kümesinde (milyonlarca görüntü) önceden eğitilmiş bir ağı alıp kendi problemine uyarlama.
- **Önceden eğitilmiş (pretrained) ağırlıklar:** Ağın ImageNet'te öğrendiği, kenar/doku/şekil
  gibi **genel görsel bilgileri** taşıyan değerler.
- **Dondurma (freezing):** Bu önceden öğrenilmiş katmanların ağırlıklarını **sabit tutmak**
  (eğitim sırasında değiştirmemek). Çünkü genel görsel özellikler zaten iyi; tekrar
  öğrenmesine gerek yok. Kodda buna `requires_grad = False` denir.
- **Sınıflandırıcı katman (classifier head):** Ağın **en sonuna eklediğim**, asıl kararı veren
  küçük katman. Sadece **bunu** eğitiyorum. Gate'te bu katmanın çıkışı **2 nöron**dur (ceviz /
  değil). Gate için eğitilen parametre sayısı ~328 bin — çok küçük, o yüzden hızlı eğitildi.

👉 Özet: Gate = (donmuş EfficientNet-B0 gövdesi: genel görmeyi sağlar) + (benim eğittiğim küçük
2-çıkışlı kafa: "ceviz mi değil mi" kararını verir).

---

## 4) Gate'in verisi (Kavramlar: pozitif/negatif sınıf, veri dengesi)

Gate'in "ceviz" ile "ceviz-dışı"nı ayırmayı öğrenmesi için her iki sınıftan da örnek gösterdim.

**Pozitif sınıf (walnut_leaf) — 4.022 görüntü:** Mevcut tüm ceviz yaprağı görüntüleri (5
hastalık sınıfının hepsi birleştirildi; gate için hepsi "ceviz yaprağı" demek).

**Negatif sınıf (not_walnut_leaf) — 4.100 görüntü:** Ceviz olmayan **çeşitli** görüntüler.
Çeşitlilik şart, çünkü modelin "ceviz değil" kavramını **genellemesi** lazım. 4 kaynak:
1. **Imagenette** — günlük nesneler/sahneler (genel "ceviz değil" fikri).
2. **Oxford Flowers-102** — çiçek/bitki ("her yeşil bitkiyi ceviz sanma").
3. **Imagewoof** — hayvan/kürk (kahverengi-siyah doku çeşitliliği).
4. **Sentetik koyu dokular (kendi ürettiğim 500 görüntü)** — kahverengi/siyah düz renk,
   gradyan ve gürültü desenleri. **Asıl hata senaryosuna doğrudan panzehir.**

**Veri dengesi:** Pozitif (4.022) ≈ Negatif (4.100). Bilinçli olarak yaklaşık eşit tuttum.
- **Neden?** Eğer bir sınıf çok fazla olsaydı model **yanlı (biased)** olur, hep o sınıfı
  tahmin etmeye meyleder, doğruluk yanıltıcı çıkardı.

> **Genelleme (generalization):** Modelin, eğitimde görmediği yeni görüntülerde de doğru
> çalışabilmesi. Amaç ezber değil, genelleme.

---

## 5) Gate nasıl eğitildi? (Kavramlar: epoch, batch, loss, optimizer, validation, augmentation)

Veriyi **%70 eğitim / %15 doğrulama / %15 test** olarak böldüm.
- **Eğitim seti:** Modelin öğrendiği veri.
- **Doğrulama (validation) seti:** Eğitim sırasında modelin gidişatını kontrol ettiğim,
  öğrenmediği veri. "Ezber mi yapıyor, genelliyor mu?" buradan anlaşılır.
- **Test seti:** En sonda, hiç dokunulmamış veriyle gerçek başarıyı ölçtüğüm set.

**Epoch (dönem):** Tüm eğitim verisinin modelden bir kez geçmesi. Gate'i **15 epoch** eğittim.

**Batch (yığın):** Veri tek tek değil, gruplar hâlinde verilir. **Batch size = 32** → her
adımda 32 görüntü işlenir (hız ve kararlılık için).

**Kayıp fonksiyonu (loss — Cross-Entropy):** Modelin tahmininin gerçek cevaptan **ne kadar
uzak** olduğunu ölçen sayı. Eğitim = bu kaybı küçültmeye çalışmak.

**Optimizer (Adam):** Kaybı azaltmak için modelin ağırlıklarını **nasıl güncelleyeceğine**
karar veren algoritma. Adam, yaygın ve verimli bir optimizer'dır.
- **Öğrenme oranı (learning rate = 0,001):** Her adımda ağırlıkların ne kadar değişeceği.
  Büyük olursa kararsız, küçük olursa yavaş öğrenir.

**Veri çoğaltma (data augmentation):** Eğitim görüntülerini rastgele çevirme, döndürme, renk
oynama ile çoğaltma. **Amaç:** Modelin ezber yapmasını (overfitting) önlemek, çeşitli açı/ışıkta
da çalışmasını sağlamak.

> **Aşırı öğrenme (overfitting):** Modelin eğitim verisini "ezberleyip" yeni veride başarısız
> olması. Veri çoğaltma ve dropout (rastgele nöron kapatma) ile engellenir.

**Sonuç:** Gate, daha ilk epoch'ta yüksek doğruluğa ulaştı ve **test doğruluğu %99,92** oldu.
Eğitim ile doğrulama eğrileri birbirine yakın seyretti → ezber yok, genelleme iyi.

---

## 6) Gate çalışırken ne oluyor? (Kavram: olasılık, eşik — threshold)

Bir görüntü geldiğinde adım adım:
1. Görüntü 224×224 boyutuna getirilir, sayısal bir **tensöre** (çok boyutlu sayı dizisi)
   çevrilir, ImageNet değerleriyle normalize edilir.
2. Gate modeli çalışır ve iki sınıf için olasılık üretir, örn:
   - walnut_leaf: **%99,9** / not_walnut_leaf: %0,1  → bu bir ceviz yaprağı.
   - veya walnut_leaf: **%0,0** / not_walnut_leaf: %100 → bu ceviz değil.
3. **Eşik (threshold) kontrolü:** "walnut_leaf" olasılığı **%60'ın altındaysa** görüntü
   **reddedilir** (HTTP 422). %60 ve üstündeyse hastalık modeline gönderilir.

**Eşik (threshold) nedir, neden %60?** Kararın verileceği **sınır değer**. Çok yükseltirsem
(örn. %90) bazı gerçek yapraklar yanlışlıkla reddedilebilir; çok düşürürsem (örn. %30) bazı
ceviz-dışı görüntüler sızabilir. Testte gerçek yapraklar %73–100 arası güven aldığı için %60
güvenli bir denge oldu. **Ayarlanabilir** bir parametredir.

---

## 7) Gate çalıştı mı? (Kanıt)
- Uçtan uca testte 20 ceviz-dışı görüntünün (çiçek, nesne, hayvan ve **sentetik koyu dokular**)
  **hepsi** %0'a yakın "ceviz" olasılığıyla **reddedildi**.
- Demoda kahverengi/ahşap zeminli gerçek bir fotoğraf → "Ceviz yaprağı tespit edilemedi".
- 25 gerçek ceviz yaprağı → hepsi geçti, doğru hastalık tespit edildi. (Toplam **45/45**.)

---

## 8) Tek paragraflık özet (ezber)
"Gate, hastalık modelinin önüne koyduğum **ikili (binary)** bir EfficientNet-B0 modelidir;
**transfer öğrenme** ile, gövdesi **donmuş**, sadece 2-çıkışlı sınıflandırıcı kafası eğitilmiş
hâlde, görüntünün **ceviz yaprağı olup olmadığına** karar verir. 4.022 pozitif + 4.100 çeşitli
negatif (sentetik koyu dokular dâhil) ile eğitildi, **%99,92** test doğruluğuna ulaştı. Çıkışta
'ceviz' olasılığı **%60 eşiğinin** altındaysa görüntüyü reddeder; böylece **Softmax'in kapalı
küme** doğasından kaynaklanan, ceviz-dışı koyu görüntülerin yüksek güvenle 'hastalıklı'
sayılması sorununu çözer."
