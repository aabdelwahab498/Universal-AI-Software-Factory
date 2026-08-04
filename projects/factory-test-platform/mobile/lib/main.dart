import 'package:flutter/material.dart';

void main() {
  runApp(const FactoryTestApp());
}

class FactoryTestApp extends StatelessWidget {
  const FactoryTestApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Factory Test App',
      home: Scaffold(
        appBar: AppBar(title: const Text('Mobile Factory Demo')),
        body: const Center(
          child: Text('Flutter Mobile Demo (flutter run -d chrome)'),
        ),
      ),
    );
  }
}
