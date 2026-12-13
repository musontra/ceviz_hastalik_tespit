// API yanıtını uygulama durumuna çeviren saf fonksiyonlar (HTTP'siz birim test edilebilir).
import 'dart:async';
import 'dart:convert';
import 'dart:io';

/// Sunucu adresi: derlemede `--dart-define=API_URL=http://192.168.1.20:8000/predict` ile değiştirilebilir.
const String apiUrl = String.fromEnvironment(
  'API_URL',
  defaultValue: 'https://walnut-disease-api.onrender.com/predict',
);

enum SonucTuru { basarili, yenidenCek, reddedildi, sunucuHatasi, agHatasi }

class ApiSonucu {
  final SonucTuru tur;
  final Map<String, dynamic>? veri;
  final String? mesaj;
  final String? neden; // 'unsupported' | 'quality' | 'uncertain' | null

  const ApiSonucu(this.tur, {this.veri, this.mesaj, this.neden});

  /// Turuncu (uyarı) mı, kırmızı (hata) mı gösterilsin?
  bool get uyariMi =>
      tur == SonucTuru.reddedildi || tur == SonucTuru.yenidenCek;
}

const String varsayilanRedMesaji =
    'Desteklenen bir bitki yaprağı tespit edilemedi. Lütfen yaprağı net biçimde çekin.';
const String sunucuHataMesaji =
    'Sunucuda bir hata oluştu. Lütfen biraz sonra tekrar deneyin.';

/// HTTP durum kodu + gövde → ApiSonucu.
ApiSonucu yanitiCoz(int durumKodu, String govde) {
  if (durumKodu == 200) {
    final Map<String, dynamic> veri;
    try {
      veri = jsonDecode(govde) as Map<String, dynamic>;
    } catch (_) {
      return const ApiSonucu(SonucTuru.sunucuHatasi, mesaj: sunucuHataMesaji);
    }
    if (veri['status'] == 'retake') {
      return ApiSonucu(
        SonucTuru.yenidenCek,
        veri: veri,
        mesaj: (veri['message'] ?? 'Sonuç belirsiz; fotoğrafı yeniden çekin.')
            .toString(),
        neden: (veri['retake_reason'] ?? 'uncertain').toString(),
      );
    }
    return ApiSonucu(SonucTuru.basarili, veri: veri);
  }
  if (durumKodu == 422) {
    try {
      final detay = jsonDecode(govde)['detail'];
      if (detay is Map && detay['message'] != null) {
        return ApiSonucu(
          SonucTuru.reddedildi,
          mesaj: detay['message'].toString(),
          neden: detay['reason']?.toString(),
        );
      }
    } catch (_) {}
    return const ApiSonucu(SonucTuru.reddedildi, mesaj: varsayilanRedMesaji);
  }
  if (durumKodu == 400) {
    try {
      final detay = jsonDecode(govde)['detail'];
      final m = detay is Map ? detay['message'] : detay;
      if (m != null) {
        return ApiSonucu(SonucTuru.sunucuHatasi, mesaj: m.toString());
      }
    } catch (_) {}
  }
  return const ApiSonucu(SonucTuru.sunucuHatasi, mesaj: sunucuHataMesaji);
}

/// İstek sırasında oluşan istisna → kullanıcı mesajı.
ApiSonucu agHatasiniCoz(Object hata) {
  if (hata is TimeoutException) {
    return const ApiSonucu(
      SonucTuru.agHatasi,
      mesaj:
          'Sunucu zamanında yanıt vermedi. Sunucu uyanıyor olabilir; '
          'birkaç saniye sonra tekrar deneyin.',
    );
  }
  if (hata is SocketException || hata is HttpException) {
    return const ApiSonucu(
      SonucTuru.agHatasi,
      mesaj: 'Sunucuya bağlanılamadı. İnternet bağlantınızı kontrol edin.',
    );
  }
  return const ApiSonucu(
    SonucTuru.agHatasi,
    mesaj: 'Beklenmeyen bir bağlantı hatası oluştu. Lütfen tekrar deneyin.',
  );
}
