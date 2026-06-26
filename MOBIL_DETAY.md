# MOBİL UYGULAMA & DAĞITIM — Sırasıyla Ne Yaptık
### Kavramlar açıklamasıyla

---

## 0) ÖNCE EN ÖNEMLİ NOKTA: Model telefonda DEĞİL, sunucuda çalışıyor

🎯 Jüri büyük olasılıkla bunu sorar. Net cevap:

Bu proje **istemci-sunucu (client-server)** mimarisidir. Yani:
- **Telefon (istemci):** Sadece fotoğraf çeker ve sonucu **gösterir**. Yapay zekâ hesabı YAPMAZ.
- **Sunucu (backend):** İki model (gate + hastalık) **sunucuda** çalışır; ağır işi o yapar.

**Akış:** Telefon fotoğrafı **internet üzerinden** sunucuya gönderir → sunucu modelleri
çalıştırır → sonucu (JSON) telefona geri yollar → telefon ekranda gösterir.

> **Neden böyle?** Derin öğrenme modelleri ağırdır; sunucuda çalıştırmak daha kolay ve her
> telefonda sorunsuz çalışır. **Alternatif** (gelecek çalışma): modeli TensorFlow Lite/ONNX'e
> çevirip **telefonun içinde**, internetsiz çalıştırmak. Şu an internet gerekiyor.

**Kavramlar:**
- **İstemci (client):** Hizmeti kullanan taraf (mobil uygulama).
- **Sunucu (server):** Hizmeti veren, işi yapan bilgisayar (Render'da).
- **API (Application Programming Interface):** İki yazılımın birbiriyle konuşma arayüzü/
  "menüsü". Telefon, sunucunun API'sine "şu fotoğrafı analiz et" isteği gönderir.

---

## SIRASIYLA YAPTIKLARIMIZ

## 1) Backend (sunucu yazılımı) — FastAPI ile

İki modeli internet üzerinden erişilebilir kılmak için bir **API sunucusu** yazdım.

- **FastAPI:** Python ile hızlı API yazmayı sağlayan bir çatı (framework).
- **Uç nokta (endpoint):** API'nin tek tek "adresleri/işlevleri". Benim iki uç noktam var:
  - `GET /health` → "sunucu ayakta mı, modeller yüklü mü?" bilgisi.
  - `POST /predict` → fotoğraf gönderilen, sonuç dönen asıl uç nokta.
- **HTTP istek/yanıt (request/response):** İnternette istemci-sunucu konuşma biçimi. Telefon
  bir **istek** yollar, sunucu bir **yanıt** döner.
  - **POST:** Sunucuya **veri (fotoğraf) gönderen** istek türü.
  - **multipart/form-data:** Dosya (görüntü) göndermek için kullanılan istek biçimi.
- **JSON:** Yanıtın yazıldığı, hem makine hem insan okuyabilen metin biçimi (Ek-1'deki çıktı).
- **HTTP durum kodları:** Sonucun türünü belirten sayılar:
  - **200** → Başarılı (ceviz yaprağı, tahmin döndü).
  - **422** → Reddedildi (gate "ceviz değil" dedi).

`/predict` içindeki mantık (iki aşamanın birleştiği yer):
```
fotoğraf al → tensöre çevir
   → GATE modelini çalıştır
      → "ceviz" olasılığı < %60 ?  → 422 RET
      → değilse → HASTALIK modelini çalıştır → 200 + sonuç(JSON)
```

---

## 2) Modelleri sunucuya yerleştirme

Eğittiğim model dosyalarını backend'in yanına koydum:
- `backend/models/best_model_efficientnet.pth` → hastalık modeli (ağırlıkları)
- `backend/models/best_model_gate.pth` → gate modeli
- `class_names.json`, `gate_class_names.json` → sınıf isimleri

> **.pth dosyası:** PyTorch'un eğitilmiş model **ağırlıklarını** sakladığı dosya. Mimariyi
> kodda kurup bu ağırlıkları "yüklüyoruz" (load).

Sunucu açılışta iki modeli de belleğe yükler ve hazır bekler.

---

## 3) Dağıtım (deployment) — Render'a yükleme

Backend'i benim bilgisayarımda değil, **7/24 açık bir sunucuda** çalıştırmak gerekiyordu.

- **Dağıtım (deployment):** Yazılımı, herkesin erişebileceği bir sunucuya **kurup yayına alma**.
- **Render:** Uygulamayı internette barındıran (hosting) bir bulut servisi.
- **Nasıl çalışıyor?** Kodu **GitHub'a** gönderdim (`git push`); Render bu depoya bağlı olduğu
  için **otomatik** olarak yeni sürümü alıp yayına aldı.
  - **GitHub / git:** Kod sürüm-kontrol ve depolama sistemi.
  - **Procfile:** Render'a "uygulamayı şu komutla başlat" diyen dosya
    (`uvicorn main:app ...`).
- Sonuç: Sabit bir adres → `https://walnut-disease-api.onrender.com`

> 🎯 **Bu oturumda ne yaptık:** Gate'i ekledikten sonra güncel backend'i (gate modeliyle)
> GitHub'a push'ladım, Render otomatik yeniden dağıttı; `/health` çıktısında `gate_enabled:true`
> görerek canlıda gate'in aktif olduğunu doğruladık.

> **Cold start (soğuk başlangıç):** Render'ın ücretsiz katmanı, bir süre istek gelmezse uykuya
> geçer; ilk istek gelince ~80 sn'de uyanır. (Bu, demoda önemli — aşağıda.)

---

## 4) Mobil uygulama — Flutter ile

Kullanıcının yüz yüze geleceği arayüz.

- **Flutter:** Tek kod tabanıyla hem Android hem iOS uygulaması üretebilen Google çatısı
  (**çapraz platform / cross-platform**).
- **Dart:** Flutter'ın programlama dili.
- Uygulamanın işi basit: **kameradan/galeriden** fotoğraf seç → API'ye **gönder** → dönen
  sonucu (hastalık, güven, belirti, tedavi) **şık bir ekranda göster**.
- Uygulama içinde sabit bir adres var: `API_URL = .../predict` (Render adresimiz).
- **422 yakalama:** Sunucu "ceviz değil" (422) dönerse, uygulama bunu yakalayıp kullanıcıya
  **"Ceviz yaprağı tespit edilemedi"** uyarısı gösterir. Yani gate'in kararı doğrudan ekrana
  yansır.

---

## 5) APK üretme (uygulamayı kurulabilir dosyaya çevirme)

- **APK (Android Package):** Android'in **kurulum dosyası** (Windows'taki .exe gibi).
- Komut: `flutter build apk --release`
- **release vs debug:** *Debug* = geliştirme/test sürümü; *release* = optimize edilmiş, son
  kullanıcıya verilecek sürüm.
- Çıktı: `app-release.apk` (~42 MB). Telefona atıp kurduk.

---

## 6) Telefona kurarken çözdüğümüz 2 GERÇEK sorun 🎯

Bunlar sunumda "karşılaştığım zorluklar ve çözümleri" diye anlatabileceğin güçlü noktalar.

### Sorun A — İnternet izni eksikti
- **Belirti:** Release APK'da uygulama sunucuya hiç bağlanamıyordu ("bağlantı hatası").
- **Sebep:** Flutter, **INTERNET iznini** otomatik olarak yalnızca *debug* sürümüne ekler;
  *release* sürümünde ana **AndroidManifest.xml**'de yoksa uygulama hiç ağ isteği yapamaz.
  - **AndroidManifest.xml:** Uygulamanın izinlerini/ayarlarını tanımlayan dosya.
  - **İzin (permission):** Android'de uygulamanın ne yapabileceğinin kuralı (internet, kamera…).
- **Çözüm:** Manifest'e `<uses-permission android:name="android.permission.INTERNET"/>` ekleyip
  APK'yı yeniden derledim. → Çalıştı.

### Sorun B — Soğuk başlangıç zaman aşımı
- **Belirti:** İlk istekte "bağlantı kurulamadı" hatası.
- **Sebep:** Render uykudayken uyanması ~80 sn sürüyor; uygulamanın **zaman aşımı (timeout)**
  60 sn'ydi → süre dolup hata veriyordu.
  - **Timeout (zaman aşımı):** Bir isteğin "pes etmeden" beklediği azami süre.
- **Çözüm:** Zaman aşımını **60 → 120 sn**'ye çıkardım; hata mesajını da "sunucu uyanıyor
  olabilir" diye bilgilendirici yaptım. → İlk istek artık beklese de başarılı oluyor.

> **Demo altın kuralı:** Sunumdan hemen önce tarayıcıda `/health` adresini açıp sunucuyu
> **uyandır**; böylece demoda ilk istek anında cevap verir.

---

## 7) Tek paragraflık özet (ezber)
"Sistemi mobilde kullanılabilir kılmak için **istemci-sunucu** mimarisi kurdum: modeller
telefonda değil, **sunucuda** çalışıyor. İki modeli **FastAPI** ile bir **API**'ye sardım,
GitHub üzerinden **Render**'a dağıttım (sabit adres + 7/24 erişim). Arayüzü **Flutter** ile
geliştirdim; uygulama fotoğrafı `/predict` uç noktasına yolluyor, dönen JSON'ı gösteriyor,
gate reddederse (HTTP 422) 'ceviz değil' uyarısı veriyor. Uygulamayı **release APK**'ya çevirip
telefona kurdum; bu sırada **internet izni** ve **soğuk-başlangıç zaman aşımı** sorunlarını
çözdüm. Gelecek çalışma: modeli **cihaz-üstü (TFLite/ONNX)** çalıştırıp internet bağımlılığını
kaldırmak."

---

## 8) Akış şeması (sözle)
```
[Telefon/Flutter]  --(fotoğraf, HTTP POST)-->  [Render: FastAPI]
                                                    |
                                              1) GATE modeli
                                                    |
                                   ceviz değil? --(HTTP 422)--> "Ceviz değil" uyarısı
                                                    |
                                              2) HASTALIK modeli
                                                    |
[Telefon ekranı]  <--(sonuç, JSON/HTTP 200)--  hastalık + güven + tedavi
```
