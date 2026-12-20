import 'dart:io';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';
import 'package:image_picker/image_picker.dart';

import 'api_yanit.dart';

void main() {
  runApp(const WalnutApp());
}

// ─── TEMA ────────────────────────────────────────────────────────────────────
const String appTitle = 'Bitki Hastalık Tespiti';
const Color brandGreen = Color(0xFF2E7D32);

class WalnutApp extends StatelessWidget {
  const WalnutApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: appTitle,
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: brandGreen,
          brightness: Brightness.light,
        ),
        useMaterial3: true,
        fontFamily: 'Roboto',
        scaffoldBackgroundColor: const Color(0xFFF4F7F4),
        inputDecorationTheme: InputDecorationTheme(
          filled: true,
          fillColor: Colors.white,
          border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
        ),
      ),
      home: const HomePage(),
    );
  }
}

// ─── ANA SAYFA ───────────────────────────────────────────────────────────────
class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  File? _selectedImage;
  bool _isLoading = false;
  Map<String, dynamic>? _result;
  String? _errorMessage;
  bool _errorIsWarning =
      false; // turuncu uyarı (yeniden çek / desteklenmeyen) mı, kırmızı hata mı
  int? _totalMs; // uçtan uca süre (istek gönderildi → yanıt alındı), ms
  String? _selectedPlant; // null = otomatik (bitki seçimi yok)

  // Backend /plants anahtarları (plant_map.json "bitki") ve Türkçe adları
  static const Map<String, String> _plants = {
    'Apple': 'Elma',
    'Apricot': 'Kayısı',
    'Bean': 'Fasulye',
    'Cherry': 'Kiraz',
    'Corn': 'Mısır',
    'Fig': 'İncir',
    'Grape': 'Üzüm',
    'Loquat': 'Yenidünya',
    'Pear': 'Armut',
    'Persimmon': 'Hurma',
    'Tomato': 'Domates',
    'Walnut': 'Ceviz',
  };

  final ImagePicker _picker = ImagePicker();

  // Kameradan fotoğraf çek
  Future<void> _pickFromCamera() async {
    final XFile? photo = await _picker.pickImage(
      source: ImageSource.camera,
      imageQuality: 85,
      maxWidth: 1024,
      maxHeight: 1024,
    );
    if (photo != null) {
      setState(() {
        _selectedImage = File(photo.path);
        _result = null;
        _errorMessage = null;
      });
    }
  }

  // Galeriden fotoğraf seç
  Future<void> _pickFromGallery() async {
    final XFile? photo = await _picker.pickImage(
      source: ImageSource.gallery,
      imageQuality: 85,
      maxWidth: 1024,
      maxHeight: 1024,
    );
    if (photo != null) {
      setState(() {
        _selectedImage = File(photo.path);
        _result = null;
        _errorMessage = null;
      });
    }
  }

  // API'ye gönder ve tahmin al
  Future<void> _analyze() async {
    if (_selectedImage == null) return;

    setState(() {
      _isLoading = true;
      _errorMessage = null;
      _result = null;
      _totalMs = null;
    });

    final stopwatch = Stopwatch()..start();
    try {
      final request = http.MultipartRequest('POST', Uri.parse(apiUrl));
      request.files.add(
        await http.MultipartFile.fromPath(
          'file',
          _selectedImage!.path,
          contentType: MediaType('image', 'jpeg'),
        ),
      );
      if (_selectedPlant != null) {
        request.fields['plant'] = _selectedPlant!;
      }

      final response = await request.send().timeout(
        const Duration(seconds: 120),
      );
      final responseBody = await response.stream.bytesToString();
      stopwatch.stop();
      _show(yanitiCoz(response.statusCode, responseBody), stopwatch);
    } catch (e) {
      stopwatch.stop();
      _show(agHatasiniCoz(e), stopwatch);
    }
  }

  void _show(ApiSonucu sonuc, Stopwatch stopwatch) {
    if (!mounted) return;
    setState(() {
      _isLoading = false;
      _totalMs = stopwatch.elapsedMilliseconds;
      if (sonuc.veri != null) {
        _result = sonuc.veri;
      } else {
        _errorMessage = sonuc.mesaj;
        _errorIsWarning = sonuc.uyariMi;
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        centerTitle: true,
        title: const Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.eco, size: 22),
            SizedBox(width: 8),
            Text(
              appTitle,
              style: TextStyle(fontWeight: FontWeight.bold, fontSize: 19),
            ),
          ],
        ),
        backgroundColor: brandGreen,
        foregroundColor: Colors.white,
        elevation: 0,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Görüntü kartı
            _buildImageCard(),
            const SizedBox(height: 16),

            // Fotoğraf seçme butonları
            Row(
              children: [
                Expanded(
                  child: _buildActionButton(
                    icon: Icons.photo_camera_outlined,
                    label: 'Kamera',
                    onPressed: _isLoading ? null : _pickFromCamera,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: _buildActionButton(
                    icon: Icons.photo_library_outlined,
                    label: 'Galeri',
                    onPressed: _isLoading ? null : _pickFromGallery,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),

            // Bitki seçimi (isteğe bağlı)
            DropdownButtonFormField<String?>(
              initialValue: _selectedPlant,
              decoration: const InputDecoration(
                labelText: 'Bitki (isteğe bağlı)',
                prefixIcon: Icon(Icons.local_florist_outlined),
                helperText:
                    'Bitkiyi biliyorsanız seçin; sonuç daha isabetli olur.',
              ),
              items: [
                const DropdownMenuItem<String?>(
                  value: null,
                  child: Text('Otomatik (bitkiyi model belirlesin)'),
                ),
                ..._plants.entries.map(
                  (e) => DropdownMenuItem<String?>(
                    value: e.key,
                    child: Text(e.value),
                  ),
                ),
              ],
              onChanged: _isLoading
                  ? null
                  : (v) => setState(() => _selectedPlant = v),
            ),
            const SizedBox(height: 12),

            // Analiz butonu (fotoğraf seçilene kadar pasif)
            FilledButton.icon(
              onPressed: (_isLoading || _selectedImage == null)
                  ? null
                  : _analyze,
              icon: _isLoading
                  ? const SizedBox(
                      width: 20,
                      height: 20,
                      child: CircularProgressIndicator(
                        color: Colors.white,
                        strokeWidth: 2,
                      ),
                    )
                  : const Icon(Icons.search),
              label: Text(_isLoading ? 'Analiz ediliyor...' : 'Analiz Et'),
              style: FilledButton.styleFrom(
                backgroundColor: brandGreen,
                foregroundColor: Colors.white,
                padding: const EdgeInsets.symmetric(vertical: 16),
                textStyle: const TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.bold,
                ),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
              ),
            ),

            // Hata mesajı
            if (_errorMessage != null) ...[
              const SizedBox(height: 16),
              _buildErrorCard(),
            ],

            // Sonuç kartı
            if (_result != null) ...[
              const SizedBox(height: 16),
              _buildResultCard(),
            ],

            // İlk açılışta çekim ipuçları
            if (_result == null && _errorMessage == null && !_isLoading) ...[
              const SizedBox(height: 16),
              _buildTipsCard(),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildImageCard() {
    return Container(
      height: 260,
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.08),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(16),
        child: _selectedImage != null
            ? Image.file(_selectedImage!, fit: BoxFit.cover)
            : Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(
                    Icons.add_a_photo_outlined,
                    size: 64,
                    color: brandGreen.withValues(alpha: 0.35),
                  ),
                  const SizedBox(height: 12),
                  Text(
                    'Bir yaprak fotoğrafı çekin veya seçin',
                    style: TextStyle(color: Colors.grey.shade600, fontSize: 16),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    '12 bitki · 52 sınıf',
                    style: TextStyle(color: Colors.grey.shade500, fontSize: 13),
                  ),
                ],
              ),
      ),
    );
  }

  Widget _buildActionButton({
    required IconData icon,
    required String label,
    required VoidCallback? onPressed,
  }) {
    return OutlinedButton.icon(
      onPressed: onPressed,
      icon: Icon(icon),
      label: Text(label),
      style: OutlinedButton.styleFrom(
        foregroundColor: brandGreen,
        backgroundColor: Colors.white,
        side: BorderSide(color: brandGreen.withValues(alpha: 0.5)),
        padding: const EdgeInsets.symmetric(vertical: 14),
        textStyle: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      ),
    );
  }

  Widget _buildTipsCard() {
    const tips = [
      'Tek bir yaprağı yakından ve ekranı dolduracak şekilde çekin.',
      'Telefonu sabit tutun, yaprağa odaklanın.',
      'Gün ışığında çekin; doğrudan güneş ve karanlıktan kaçının.',
    ];
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: brandGreen.withValues(alpha: 0.15)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildSectionTitle(
            Icons.tips_and_updates_outlined,
            'İyi bir sonuç için',
            brandGreen,
          ),
          const SizedBox(height: 8),
          ...tips.map((t) => _buildListItem(t, brandGreen)),
          const SizedBox(height: 8),
          Text(
            'Sonuçlar ön değerlendirmedir; kesin tanı için ziraat mühendisine danışın.',
            style: TextStyle(fontSize: 12, color: Colors.grey.shade600),
          ),
        ],
      ),
    );
  }

  Widget _buildErrorCard() {
    final bool isWarning = _errorIsWarning;
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: isWarning ? Colors.orange.shade50 : Colors.red.shade50,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: isWarning ? Colors.orange.shade200 : Colors.red.shade200,
        ),
      ),
      child: Row(
        children: [
          Icon(
            isWarning ? Icons.warning_amber_rounded : Icons.error_outline,
            color: isWarning ? Colors.orange.shade400 : Colors.red.shade400,
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Text(
              _errorMessage!,
              style: TextStyle(
                color: isWarning ? Colors.orange.shade700 : Colors.red.shade700,
                fontSize: 13,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildResultCard() {
    final result = _result!;
    final bool isHealthy =
        result['is_healthy'] ?? result['disease_key'] == 'Walnut_Normal';
    final String? plant = result['plant'];
    final List predictions =
        result['top5'] ??
        (result['all_predictions'] as Map).entries
            .map((e) => {'name': e.key, 'confidence': e.value})
            .toList();
    final double confidence = result['confidence'].toDouble();
    final bool isRetake = result['status'] == 'retake';
    final Color headerColor = isRetake
        ? const Color(0xFFE65100)
        : (isHealthy ? brandGreen : const Color(0xFFC62828));

    return Container(
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.08),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Başlık
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: headerColor,
              borderRadius: const BorderRadius.only(
                topLeft: Radius.circular(16),
                topRight: Radius.circular(16),
              ),
            ),
            child: Row(
              children: [
                Icon(
                  isRetake
                      ? Icons.camera_alt_outlined
                      : (isHealthy
                            ? Icons.check_circle
                            : Icons.warning_amber_rounded),
                  color: Colors.white,
                  size: 28,
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        isRetake
                            ? 'Sonuç belirsiz — yeniden çekin'
                            : result['disease_name'],
                        style: const TextStyle(
                          color: Colors.white,
                          fontSize: 18,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      if (plant != null)
                        Text(
                          'Bitki: $plant (%${(result['plant_confidence'] as num).toStringAsFixed(1)})',
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 13,
                          ),
                        ),
                      const SizedBox(height: 6),
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 10,
                          vertical: 3,
                        ),
                        decoration: BoxDecoration(
                          color: Colors.white.withValues(alpha: 0.22),
                          borderRadius: BorderRadius.circular(20),
                        ),
                        child: Text(
                          'Güven %${confidence.toStringAsFixed(1)}',
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 12.5,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ),
                      if (!isRetake &&
                          (result['severity'] ?? '').toString().isNotEmpty)
                        Padding(
                          padding: const EdgeInsets.only(top: 6),
                          child: Text(
                            'Önem: ${result['severity']}',
                            style: const TextStyle(
                              color: Colors.white,
                              fontSize: 12.5,
                            ),
                          ),
                        ),
                    ],
                  ),
                ),
              ],
            ),
          ),

          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (result['plant_warning'] == true) ...[
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: const Color(0xFFFFF8E1),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(color: const Color(0xFFFFCC80)),
                    ),
                    child: const Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Icon(Icons.info_outline, color: Color(0xFFEF6C00)),
                        SizedBox(width: 8),
                        Expanded(
                          child: Text(
                            'Fotoğraf seçtiğiniz bitkiyle uyuşmuyor olabilir; '
                            'fotoğrafı ve bitki seçimini kontrol edin.',
                            style: TextStyle(
                              fontSize: 13,
                              color: Color(0xFF6D4C41),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                ],
                if (isRetake) ...[
                  Text(
                    (result['message'] ?? '').toString(),
                    style: const TextStyle(
                      fontSize: 14,
                      color: Color(0xFF6D4C41),
                    ),
                  ),
                  const SizedBox(height: 16),
                ] else ...[
                  Text(
                    result['description'],
                    style: const TextStyle(
                      fontSize: 14,
                      color: Color(0xFF555555),
                    ),
                  ),
                  const SizedBox(height: 16),

                  if ((result['symptoms'] as List).isNotEmpty) ...[
                    _buildSectionTitle(
                      Icons.info_outline,
                      'Belirtiler',
                      Colors.orange,
                    ),
                    const SizedBox(height: 8),
                    ...(result['symptoms'] as List).map(
                      (s) => _buildListItem(s, Colors.orange),
                    ),
                    const SizedBox(height: 16),
                  ],

                  _buildSectionTitle(
                    Icons.medical_services_outlined,
                    'Öneriler',
                    const Color(0xFF4CAF50),
                  ),
                  const SizedBox(height: 8),
                  ...(result['treatment'] as List).map(
                    (t) => _buildListItem(t, const Color(0xFF4CAF50)),
                  ),

                  const SizedBox(height: 16),
                ],

                _buildSectionTitle(
                  Icons.bar_chart,
                  isRetake
                      ? 'Olası tahminler (kesin değil)'
                      : 'En Olası Tahminler',
                  Colors.blue,
                ),
                const SizedBox(height: 8),
                ...predictions.map(
                  (p) => _buildPredictionBar(
                    p['name'].toString(),
                    (p['confidence'] as num).toDouble(),
                  ),
                ),
                const SizedBox(height: 16),
                _buildFooter(result),
              ],
            ),
          ),
        ],
      ),
    );
  }

  /// Uyarı + model sürümü + süre (hocanın istediği kayıt alanları).
  Widget _buildFooter(Map<String, dynamic> result) {
    const small = TextStyle(fontSize: 11, color: Color(0xFF777777));
    final serverMs = result['processing_ms'];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          (result['disclaimer'] ??
                  'Bu sonuç bir ön değerlendirmedir, kesin tanı değildir.')
              .toString(),
          style: const TextStyle(fontSize: 12, color: Color(0xFF6D4C41)),
        ),
        const SizedBox(height: 6),
        if (result['model_version'] != null)
          Text('Model: ${result['model_version']}', style: small),
        Text(
          'Süre: ${_totalMs ?? '-'} ms uçtan uca'
          '${serverMs != null ? ' (sunucu içi $serverMs ms)' : ''}',
          style: small,
        ),
      ],
    );
  }

  Widget _buildSectionTitle(IconData icon, String title, Color color) {
    return Row(
      children: [
        Icon(icon, color: color, size: 20),
        const SizedBox(width: 8),
        Text(
          title,
          style: TextStyle(
            fontSize: 15,
            fontWeight: FontWeight.bold,
            color: color,
          ),
        ),
      ],
    );
  }

  Widget _buildListItem(String text, Color color) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 3),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            margin: const EdgeInsets.only(top: 6),
            width: 6,
            height: 6,
            decoration: BoxDecoration(color: color, shape: BoxShape.circle),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Text(
              text,
              style: const TextStyle(fontSize: 13, color: Color(0xFF444444)),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildPredictionBar(String className, double value) {
    final shortName = className.replaceAll('Walnut_', '').replaceAll('_', ' ');
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                shortName,
                style: const TextStyle(fontSize: 12, color: Color(0xFF555555)),
              ),
              Text(
                '%${value.toStringAsFixed(1)}',
                style: const TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
          ),
          const SizedBox(height: 3),
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: LinearProgressIndicator(
              value: value / 100,
              minHeight: 6,
              backgroundColor: Colors.grey.shade200,
              valueColor: AlwaysStoppedAnimation<Color>(
                value > 50 ? const Color(0xFF4CAF50) : Colors.grey.shade400,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
