import 'package:flutter/material.dart';
import 'core/theme/app_theme.dart';
import 'features/dashboard/screens/dashboard_layout.dart';
import 'features/auth/screens/login_screen.dart';

void main() {
  runApp(const ActiveLearningApp());
}

class ActiveLearningApp extends StatefulWidget {
  const ActiveLearningApp({super.key});

  @override
  State<ActiveLearningApp> createState() => _ActiveLearningAppState();
}

class _ActiveLearningAppState extends State<ActiveLearningApp> {
  ThemeMode _themeMode = ThemeMode.light;

  void _toggleTheme() {
    setState(() {
      _themeMode = _themeMode == ThemeMode.light ? ThemeMode.dark : ThemeMode.light;
    });
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Active Learning Dashboard',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.lightTheme,
      darkTheme: AppTheme.darkTheme,
      themeMode: _themeMode,
<<<<<<< HEAD
=======
      // Temporary: Skip login for testing
      // home: DashboardLayout(onThemeToggle: _toggleTheme),
>>>>>>> origin/dashboard-final-integration
      home: const LoginScreen(),
    );
  }
}
