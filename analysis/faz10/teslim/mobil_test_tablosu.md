# Gerçek Android cihaz testi — sonuçlar (ön sonuç)

Test 20.12.2026'da öğrencinin kendi Android telefonunda yapıldı. Uygulama release APK, sunucu Render (ücretsiz plan).
Test görüntüleri `telefon_test/` klasöründedir (v4 TEST bölmesinden, seed 7; bulanık/karanlık/uzak olanlar aynı fotoğraftan
bilgisayarda üretildi, bkz. `telefon_test/KAYNAK.txt`). Görülen sonuçların bir kısmı öğrencinin sözlü aktarımıdır
("Kaynak" sütunu).

## Cihaz bilgisi

| Alan | Değer |
|---|---|
| Cihaz modeli | **bilinmiyor — öğrenciden alınacak** |
| Android sürümü | **bilinmiyor — öğrenciden alınacak** |
| Uygulama derlemesi | release APK (`bitki_teshis_release.apk`, sha256 dosyada) |
| Backend | Render, https://walnut-disease-api.onrender.com (dal faz3, `render_onnx/`) |
| `/health` → `model_version` | efficientnet_52_v4.onnx (sha256 37d4992e2df9) |
| `/health` → `gate_version` | gate_v2.onnx (sha256 a7adc556649c) |
| `/health` → `bulaniklik_min` | 217.15 (S9'dan itibaren; S1–S7 sırasında 79.62) |
| Ağ | mobil veri / Wi-Fi (öğrencinin bağlantısı) |

## Senaryolar

| # | Senaryo | Girdi | Beklenen | Görülen | Süre (ms, uçtan uca / sunucu içi) | Sonuç | Kaynak |
|---|---|---|---|---|---|---|---|
| 1 | Bitki seçmeden ceviz yaprağı | ceviz_antraknoz_1.jpg | Tahmin kartı, model sürümü, uyarı | Ceviz antraknozu %100, model sürümü ve "kesin tanı değildir" görünüyor | 3363 / 2506,5 | Geçti | ekran görüntüsü (`ekran/s1_eski_surum_*.jpg`) |
| 2 | Bitki "Ceviz" seçili | ceviz_antraknoz_1.jpg | Tahmin ya da yeniden çekin | S1 ile aynı sonuç | — | Geçti | sözlü |
| 3 | Seçilen bitkiyle uyuşmayan yaprak | "Ceviz" + elma_kahverengi_leke_1.jpg | Bitki uyuşmazlığı uyarısı | Uyarı çıktı | — | Geçti | sözlü |
| 4 | Yaprak olmayan görüntü | kamerayla rastgele nesne | "Desteklenen bir bitki yaprağı tespit edilemedi" | Aynı uyarı | — | Geçti | sözlü |
| 5 | Bulanık fotoğraf | bulanik_ceviz.jpg | Kalite uyarısı, tahmin yok | Beklendiği gibi | — | Geçti | sözlü |
| 6 | Karanlık fotoğraf | karanlik_ceviz.jpg | Kalite uyarısı | Beklendiği gibi | — | Geçti | sözlü |
| 7 | Uzaktan küçük yaprak | uzaktan_ceviz.jpg | Ret ya da "yeniden çekin" | Beklendiği gibi | — | Geçti | sözlü |
| 8 | Ağ hatası | — | Bağlantı hatası, çökme yok | **Cihazda denenmedi** (öğrenci internetini kapatamadı). Hata yolları 12 Flutter birim testiyle doğrulandı. | — | Denenmedi | — |
| 9a | Tekrar: keskin ama düz zeminli sağlıklı yaprak | ceviz_saglikli_1.jpg ×3 | Aynı karar | 3/3 "bulanık" uyarısı (netlik 196,5 < 217,15; bilinen sınırlılık) | — | Tutarlı (karar yanlış ret) | sözlü |
| 9b | Tekrar: kararsız fotoğraf | ceviz_antraknoz_2.jpg ×3 | Aynı karar | 3/3 "Sonuç belirsiz — yeniden çekin", güven %67,6 | — | Geçti | sözlü |
| 9c | Tekrar ve süre | ceviz_shot_hole_1.jpg ×3 | Aynı sonuç | 3/3 Ceviz yaprak delikliği %98,4 | 8268 / 2013,1; 3126 / 2082,6; 3469 / 1059,4 | Geçti | ekran görüntüsü (`ekran/s9_shot_hole_*.jpg`) |

## Gözlemler

- Uçtan uca süre 3,1–3,5 sn; ilk istek 8,3 sn (bağlantı kurulumu). Sunucu içi süre 1,1–2,1 sn; bilgisayarda aynı işlem
  ~0,08 sn. Fark Render ücretsiz planının düşük işlemci payından. Render uykudaysa ilk istek ≥50 sn sürebilir.
- İlk sürümde sonuç başlığındaki uzun "önem" metni harfleri alt alta diziyordu (`ekran/s1_eski_surum_*.jpg`); düzeltildi. Yeni sürümde başlık yatay, güven rozeti ve "Önem" satırı doğru görünüyor (`ekran/yeni_sonuc_baslik.jpg`); yeni ana ekran `ekran/yeni_ana_ekran.jpg`.
- Aynı görüntü için telefonda güven %67,6, bilgisayardan doğrudan gönderimde %63,2 çıktı (S9b); uygulama görüntüyü
  göndermeden önce küçültüp sıkıştırdığı için. Karar ikisinde de aynı.
- Sınırlılık: düz zeminde çekilmiş keskin sağlıklı ceviz yaprakları netlik kontrolüne takılabiliyor (v4 testte %19,55,
  bkz. `../k_netlik.json`).
- "Sunucu kapalı" senaryosu Render kullanıldığı için yapılmadı.
