import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:walnut_app/api_yanit.dart';

void main() {
  group('yanitiCoz', () {
    test('200 ve status ok → başarılı, veri korunur', () {
      final s = yanitiCoz(
        200,
        jsonEncode({'status': 'ok', 'disease_name': 'Sağlıklı'}),
      );
      expect(s.tur, SonucTuru.basarili);
      expect(s.veri!['disease_name'], 'Sağlıklı');
      expect(s.uyariMi, isFalse);
    });

    test('200 ve status alanı yok (eski sunucu) → başarılı', () {
      final s = yanitiCoz(200, jsonEncode({'disease_name': 'x'}));
      expect(s.tur, SonucTuru.basarili);
    });

    test('200 ve status retake → yeniden çek, mesaj ve neden', () {
      final s = yanitiCoz(
        200,
        jsonEncode({
          'status': 'retake',
          'retake_reason': 'uncertain',
          'message': 'Yeniden çekin',
        }),
      );
      expect(s.tur, SonucTuru.yenidenCek);
      expect(s.mesaj, 'Yeniden çekin');
      expect(s.neden, 'uncertain');
      expect(s.veri, isNotNull);
      expect(s.uyariMi, isTrue);
    });

    test('422 kalite → reddedildi, sunucu mesajı ve neden', () {
      final s = yanitiCoz(
        422,
        jsonEncode({
          'detail': {
            'reason': 'quality',
            'problem': 'blur',
            'message': 'Bulanık',
          },
        }),
      );
      expect(s.tur, SonucTuru.reddedildi);
      expect(s.mesaj, 'Bulanık');
      expect(s.neden, 'quality');
      expect(s.uyariMi, isTrue);
    });

    test('422 bozuk gövde → varsayılan ret mesajı', () {
      final s = yanitiCoz(422, 'html değil json');
      expect(s.tur, SonucTuru.reddedildi);
      expect(s.mesaj, varsayilanRedMesaji);
    });

    test('400 geçersiz bitki → sunucu mesajı gösterilir', () {
      final s = yanitiCoz(
        400,
        jsonEncode({
          'detail': {'message': 'Geçersiz bitki adı: x'},
        }),
      );
      expect(s.tur, SonucTuru.sunucuHatasi);
      expect(s.mesaj, 'Geçersiz bitki adı: x');
    });

    test('500 → genel sunucu hatası, kırmızı', () {
      final s = yanitiCoz(500, '{"detail": "Tahmin hatası"}');
      expect(s.tur, SonucTuru.sunucuHatasi);
      expect(s.mesaj, sunucuHataMesaji);
      expect(s.uyariMi, isFalse);
    });

    test('200 ama bozuk JSON → sunucu hatası', () {
      expect(yanitiCoz(200, '{').tur, SonucTuru.sunucuHatasi);
    });
  });

  group('agHatasiniCoz', () {
    test('zaman aşımı', () {
      final s = agHatasiniCoz(TimeoutException('t'));
      expect(s.tur, SonucTuru.agHatasi);
      expect(s.mesaj, contains('zamanında yanıt vermedi'));
    });

    test('bağlantı yok', () {
      final s = agHatasiniCoz(const SocketException('no route'));
      expect(s.mesaj, contains('bağlanılamadı'));
    });

    test('diğer hata', () {
      expect(agHatasiniCoz(Exception('x')).tur, SonucTuru.agHatasi);
    });
  });

  test('API adresi varsayılan olarak Render', () {
    expect(apiUrl, startsWith('https://'));
    expect(apiUrl, endsWith('/predict'));
  });
}
