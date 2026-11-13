import 'package:flutter_test/flutter_test.dart';

import 'package:walnut_app/main.dart';

void main() {
  testWidgets('Uygulama açılır ve başlık görünür', (WidgetTester tester) async {
    await tester.pumpWidget(const WalnutApp());
    expect(find.textContaining('Hastalık Tespiti'), findsWidgets);
  });
}
