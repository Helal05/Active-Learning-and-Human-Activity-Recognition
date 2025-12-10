import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';

class ActiveLearningScreen extends StatelessWidget {
  const ActiveLearningScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Active Learning (Human-in-the-Loop)',
                  style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                        fontWeight: FontWeight.bold,
                      ),
                ),
                const SizedBox(height: 8),
                Text(
                  'Review uncertain events to improve model accuracy.',
                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        color: Colors.grey,
                      ),
                ),
              ],
            ),
            Chip(
              label: const Text('Queue: 12 Events'),
              backgroundColor: Colors.orange.withOpacity(0.2),
              labelStyle: const TextStyle(color: Colors.orange),
            ),
          ],
        ),
        const SizedBox(height: 32),
        Expanded(
          child: Center(
            child: Container(
              constraints: const BoxConstraints(maxWidth: 800),
              child: Card(
                elevation: 4,
                child: Column(
                  children: [
                    // Image Preview (Mock)
                    Expanded(
                      child: Container(
                        width: double.infinity,
                        decoration: BoxDecoration(
                          color: Colors.black,
                          borderRadius: const BorderRadius.vertical(top: Radius.circular(12)),
                          image: const DecorationImage(
                            image: NetworkImage('https://via.placeholder.com/800x450'), // Replace with local asset later
                            fit: BoxFit.cover,
                          ),
                        ),
                        child: Stack(
                          children: [
                            Positioned(
                              top: 16,
                              right: 16,
                              child: Container(
                                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                                decoration: BoxDecoration(
                                  color: Colors.black.withOpacity(0.7),
                                  borderRadius: BorderRadius.circular(4),
                                ),
                                child: const Text(
                                  'Confidence: 45%',
                                  style: TextStyle(color: Colors.orange, fontWeight: FontWeight.bold),
                                ),
                              ),
                            ),
                            Center(
                              child: Container(
                                padding: const EdgeInsets.all(16),
                                decoration: BoxDecoration(
                                  border: Border.all(color: Colors.red, width: 2),
                                ),
                                child: const Text(
                                  'Unsafe Behavior?',
                                  style: TextStyle(color: Colors.red, fontWeight: FontWeight.bold, backgroundColor: Colors.black54),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                    // Action Bar
                    Padding(
                      padding: const EdgeInsets.all(24.0),
                      child: Row(
                        children: [
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  'Predicted: Unsafe Behavior',
                                  style: Theme.of(context).textTheme.titleLarge,
                                ),
                                const Text(
                                  'Camera 04 • Warehouse Zone B • 10:42 AM',
                                  style: TextStyle(color: Colors.grey),
                                ),
                              ],
                            ),
                          ),
                          const SizedBox(width: 24),
                          _buildActionButton(
                            context,
                            label: 'Deny (False Positive)',
                            icon: LucideIcons.x,
                            color: Colors.red,
                            onTap: () {},
                          ),
                          const SizedBox(width: 16),
                          _buildActionButton(
                            context,
                            label: 'Confirm (Retrain)',
                            icon: LucideIcons.check,
                            color: Colors.green,
                            onTap: () {},
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildActionButton(BuildContext context,
      {required String label, required IconData icon, required Color color, required VoidCallback onTap}) {
    return ElevatedButton.icon(
      onPressed: onTap,
      style: ElevatedButton.styleFrom(
        backgroundColor: color,
        foregroundColor: Colors.white,
        padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
      ),
      icon: Icon(icon, size: 20),
      label: Text(label, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
    );
  }
}
