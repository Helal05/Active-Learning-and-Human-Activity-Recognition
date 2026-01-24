import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';
import 'logout_dialog.dart';

class AppSidebar extends StatelessWidget {
  final int selectedIndex;
  final Function(int) onDestinationSelected;

  const AppSidebar({
    super.key,
    required this.selectedIndex,
    required this.onDestinationSelected,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(16.0),
      child: Card(
        elevation: 3,
        shadowColor: Colors.black.withValues(alpha: 0.1),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(20),
        ),
        child: Container(
          width: 260,
          padding: const EdgeInsets.symmetric(vertical: 20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Padding(
                padding: EdgeInsets.symmetric(horizontal: 24.0, vertical: 8),
                child: Text(
                  'MENU',
                  style: TextStyle(
                    fontSize: 11,
                    fontWeight: FontWeight.w600,
                    color: Colors.grey,
                    letterSpacing: 1.5,
                  ),
                ),
              ),
              const SizedBox(height: 12),
              _buildNavItem(context, 'Dashboard', LucideIcons.trendingUp, 0),
              _buildNavItem(context, 'Monitoring', LucideIcons.activity, 1),
              _buildNavItem(context, 'Violation Details', LucideIcons.alertTriangle, 2),
              _buildNavItem(context, 'AI Reports', LucideIcons.fileText, 3),
              _buildNavItem(context, 'Active Learning', LucideIcons.brainCircuit, 4),
              _buildNavItem(context, 'History', LucideIcons.history, 5),
              const Divider(height: 32, thickness: 1),
              _buildNavItem(context, 'Settings', LucideIcons.settings, 6),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildNavItem(BuildContext context, String label, IconData icon, int index) {
    final isSelected = selectedIndex == index;
    return InkWell(
      onTap: () => onDestinationSelected(index),
      hoverColor: const Color(0xFF2196F3).withValues(alpha: 0.05),
      borderRadius: BorderRadius.circular(14),
      child: Container(
        margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 3),
        padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
        decoration: BoxDecoration(
          color: isSelected ? const Color(0xFF2196F3).withValues(alpha: 0.12) : Colors.transparent,
          borderRadius: BorderRadius.circular(14),
          border: isSelected 
            ? Border.all(color: const Color(0xFF2196F3).withValues(alpha: 0.3), width: 1.5)
            : null,
        ),
        child: Row(
          children: [
            Icon(
              icon,
              size: 20,
              color: isSelected ? const Color(0xFF2196F3) : Colors.grey.shade600,
            ),
            const SizedBox(width: 14),
            Text(
              label,
              style: TextStyle(
                fontSize: 15,
                color: isSelected ? const Color(0xFF2196F3) : Colors.grey.shade700,
                fontWeight: isSelected ? FontWeight.w600 : FontWeight.w500,
                letterSpacing: 0.2,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
