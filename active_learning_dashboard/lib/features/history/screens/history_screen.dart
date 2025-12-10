import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';

class HistoryScreen extends StatelessWidget {
  const HistoryScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Activity History & Logs',
          style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                fontWeight: FontWeight.bold,
              ),
        ),
        const SizedBox(height: 24),
        Expanded(
          child: Card(
            child: ListView.separated(
              itemCount: 10,
              separatorBuilder: (context, index) => const Divider(height: 1),
              itemBuilder: (context, index) {
                return ListTile(
                  leading: CircleAvatar(
                    backgroundColor: index % 3 == 0 ? Colors.red.withOpacity(0.2) : Colors.blue.withOpacity(0.2),
                    child: Icon(
                      index % 3 == 0 ? LucideIcons.alertTriangle : LucideIcons.checkCircle,
                      color: index % 3 == 0 ? Colors.red : Colors.blue,
                      size: 20,
                    ),
                  ),
                  title: Text(
                    index % 3 == 0 ? 'Safety Violation Detected' : 'Routine Check Completed',
                    style: const TextStyle(fontWeight: FontWeight.bold),
                  ),
                  subtitle: Text('Camera 0${(index % 4) + 1} • Zone A • ${10 + index}:00 AM'),
                  trailing: const Icon(LucideIcons.chevronRight, size: 16, color: Colors.grey),
                  onTap: () {},
                );
              },
            ),
          ),
        ),
      ],
    );
  }
}
