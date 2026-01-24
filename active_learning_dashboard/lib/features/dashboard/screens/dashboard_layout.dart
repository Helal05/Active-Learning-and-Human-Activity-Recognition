import 'package:flutter/material.dart';
import '../../../shared/widgets/app_sidebar.dart';
import '../../../shared/widgets/app_header.dart';
import 'overview_screen.dart';
import 'monitoring_screen.dart';
import 'violation_details_screen.dart';
import 'reports_screen.dart';
import '../../active_learning/screens/active_learning_screen.dart';
import '../../history/screens/history_screen.dart';

class DashboardLayout extends StatefulWidget {
  final VoidCallback onThemeToggle;
  
  const DashboardLayout({super.key, required this.onThemeToggle});

  @override
  State<DashboardLayout> createState() => _DashboardLayoutState();
}

class _DashboardLayoutState extends State<DashboardLayout> {
  int _selectedIndex = 0;

  final List<Widget> _screens = [
    const OverviewScreen(),
    const MonitoringScreen(),
    const ViolationDetailsScreen(),
    const ReportsScreen(),
    const ActiveLearningScreen(),
    const HistoryScreen(),
    const Center(child: Text('Settings Screen')),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppHeader(onThemeToggle: widget.onThemeToggle),
      body: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          AppSidebar(
            selectedIndex: _selectedIndex,
            onDestinationSelected: (index) {
              setState(() {
                _selectedIndex = index;
              });
            },
          ),
          Expanded(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(0, 16, 16, 16),
              child: _screens[_selectedIndex],
            ),
          ),
        ],
      ),
    );
  }
}
