// L'ecran s'affiche avec le dossier de Mme Benali et son bouton Verifier.
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';

import 'package:app_fraude/main.dart';

void main() {
  testWidgets('ecran de verification', (WidgetTester tester) async {
    await tester.pumpWidget(const MaterialApp(home: EcranVerification()));
    expect(find.text('Controle de fraude'), findsOneWidget);
    expect(find.text('1800'), findsOneWidget);
    expect(find.text('30'), findsOneWidget);
    expect(find.text('Operation de nuit'), findsOneWidget);
    expect(find.text('Verifier'), findsOneWidget);
  });
}
