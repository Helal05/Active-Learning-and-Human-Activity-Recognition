import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';

class MonitoringScreen extends StatelessWidget {
  const MonitoringScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(
              'Live Monitoring',
              style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            ElevatedButton.icon(
              onPressed: () {},
              icon: const Icon(LucideIcons.plus),
              label: const Text('Add Camera'),
            ),
          ],
        ),
        const SizedBox(height: 24),
        Expanded(
          child: GridView.builder(
            gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
              crossAxisCount: 3, // Responsive: 2 on tablet, 3 on desktop
              childAspectRatio: 16 / 9,
              crossAxisSpacing: 16,
              mainAxisSpacing: 16,
            ),
            itemCount: 6,
            itemBuilder: (context, index) {
              return _buildCameraFeed(context, index);
            },
          ),
        ),
      ],
    );
  }

  Widget _buildCameraFeed(BuildContext context, int index) {
    return Card(
      clipBehavior: Clip.antiAlias,
      child: Stack(
        fit: StackFit.expand,
        children: [
          // Simulated Feed
          Container(
            color: Colors.black87,
            child: Center(
              child: Icon(LucideIcons.camera, size: 48, color: Colors.white.withOpacity(0.2)),
            ),
          ),
          // Overlay Info
          Positioned(
            top: 8,
            left: 8,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: BoxDecoration(
                color: Colors.black.withOpacity(0.6),
                borderRadius: BorderRadius.circular(4),
              ),
              child: Text(
                'CAM-0${index + 1}',
                style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold),
              ),
            ),
          ),
          // Status Indicator
          Positioned(
            top: 8,
            right: 8,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: BoxDecoration(
                color: Colors.red.withOpacity(0.8), // Recording
                borderRadius: BorderRadius.circular(4),
              ),
              child: const Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.circle, size: 8, color: Colors.white),
                  SizedBox(width: 4),
                  Text('REC', style: TextStyle(color: Colors.white, fontSize: 10)),
                ],
              ),
            ),
          ),
          // Simulated Bounding Box (Randomly placed)
          if (index % 2 == 0)
            Positioned(
              left: 50,
              top: 40,
              child: Container(
                width: 60,
                height: 120,
                decoration: BoxDecoration(
                  border: Border.all(color: Colors.green, width: 2),
                ),
                child: const Align(
                  alignment: Alignment.topCenter,
                  child: Text(
                    'Person 98%',
                    style: TextStyle(color: Colors.green, fontSize: 10, backgroundColor: Colors.black54),
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}
