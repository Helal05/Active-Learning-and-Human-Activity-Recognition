import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';
import '../widgets/stat_card.dart';
import '../widgets/activity_chart.dart';

class OverviewScreen extends StatefulWidget {
  const OverviewScreen({super.key});

  @override
  State<OverviewScreen> createState() => _OverviewScreenState();
}

class _OverviewScreenState extends State<OverviewScreen> {
  String selectedTimeframe = 'All-time';
  String selectedPeople = 'All';
  String selectedTopic = 'All';

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Large Title
          Text(
            'Dashboard',
            style: Theme.of(context).textTheme.headlineLarge?.copyWith(
              fontWeight: FontWeight.w300,
              letterSpacing: -0.5,
              fontSize: 42,
            ),
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              _buildDropdown('Timeframe', selectedTimeframe, (value) {
                setState(() => selectedTimeframe = value);
              }),
              const SizedBox(width: 16),
              _buildDropdown('People', selectedPeople, (value) {
                setState(() => selectedPeople = value);
              }),
              const SizedBox(width: 16),
              _buildDropdown('Topic', selectedTopic, (value) {
                setState(() => selectedTopic = value);
              }),
            ],
          ),
          const SizedBox(height: 32),
          // Top Stats Row
          Row(
            children: [
              Expanded(
                child: _buildLargeStatCard(
                  title: 'ACTIVE WORKERS',
                  value: '67',
                  subtitle: '/80',
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildLargeStatCard(
                  title: 'Produced Items/mo',
                  value: '2734',
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildLargeStatCard(
                  title: 'Av. Work Hours/week',
                  value: '40h 38m',
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          // Active Learning Metrics Row
          Row(
            children: [
              Expanded(
                child: _buildSmallStatCard(
                  title: 'Uncertain Samples',
                  value: '127',
                  hasChart: false,
                  icon: LucideIcons.helpCircle,
                  color: Colors.orange,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'Model Confidence',
                  value: '87.3%',
                  hasChart: false,
                  icon: LucideIcons.target,
                  color: Colors.blue,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'False Positives',
                  value: '2.1%',
                  hasChart: false,
                  icon: LucideIcons.alertTriangle,
                  color: Colors.red,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'Response Time',
                  value: '1.2s',
                  hasChart: false,
                  icon: LucideIcons.zap,
                  color: Colors.green,
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          // Second Stats Row
          Row(
            children: [
              Expanded(
                child: _buildSmallStatCard(
                  title: 'Last month\neffeciciency',
                  value: '64%',
                  hasChart: true,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'This month\nEffeciency',
                  value: '86%',
                  hasChart: true,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'Progress',
                  value: '+34%',
                  hasChart: true,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'Training Cycles',
                  value: '42',
                  hasChart: false,
                  icon: LucideIcons.refreshCw,
                  color: Colors.purple,
                ),
              ),
            ],
          ),
          const SizedBox(height: 32),
          // Charts Section
          const Row(
            children: [
              Expanded(
                child: SizedBox(
                  height: 350,
                  child: ActivityChart(title: 'SAFETY'),
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              const Expanded(
                child: SizedBox(
                  height: 350,
                  child: ActivityChart(title: 'PRODUCTION EFFECIENCY'),
                ),
              ),
              const SizedBox(width: 16),
              const Expanded(
                child: SizedBox(
                  height: 350,
                  child: ActivityChart(title: 'ON TIME ATTENDANCE'),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildDropdown(String type, String currentValue, Function(String) onChanged) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final textColor = isDark ? Colors.white : const Color(0xFF212121);
    
    // Define options for each dropdown type
    Map<String, List<String>> options = {
      'Timeframe': ['All-time', 'Today', 'This Week', 'This Month', 'Last Month', 'Last 3 Months'],
      'People': ['All', 'Active Workers', 'Supervisors', 'Trainees', 'Inactive'],
      'Topic': ['All', 'Safety', 'Productivity', 'Attendance', 'Training'],
    };

    return PopupMenuButton<String>(
      offset: const Offset(0, 45),
      color: Theme.of(context).cardColor,
      elevation: 8,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      itemBuilder: (context) {
        return (options[type] ?? ['All']).map((option) {
          final isSelected = option == currentValue;
          return PopupMenuItem<String>(
            value: option,
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(
                  isSelected ? Icons.check : Icons.check,
                  size: 16,
                  color: isSelected ? const Color(0xFF2196F3) : Colors.transparent,
                ),
                const SizedBox(width: 12),
                Text(
                  option,
                  style: TextStyle(
                    fontSize: 14,
                    fontWeight: isSelected ? FontWeight.w600 : FontWeight.normal,
                    color: isSelected ? const Color(0xFF2196F3) : textColor,
                  ),
                ),
              ],
            ),
          );
        }).toList();
      },
      onSelected: (value) {
        onChanged(value);
      },
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
        decoration: BoxDecoration(
          border: Border.all(color: isDark ? Colors.grey.shade700 : Colors.grey.shade300),
          borderRadius: BorderRadius.circular(8),
          color: Theme.of(context).cardColor,
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              '$type: $currentValue',
              style: TextStyle(fontSize: 14, fontWeight: FontWeight.w500, color: textColor),
            ),
            const SizedBox(width: 8),
            Icon(Icons.arrow_drop_down, size: 20, color: isDark ? Colors.grey.shade400 : Colors.grey.shade600),
          ],
        ),
      ),
    );
  }

  Widget _buildLargeStatCard({required String title, required String value, String? subtitle}) {
    return Card(
      elevation: 1,
      shadowColor: Colors.black.withValues(alpha: 0.05),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(10),
        side: BorderSide(color: Colors.grey.shade200, width: 1),
      ),
      child: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              title,
              style: const TextStyle(
                fontSize: 12,
                color: Colors.grey,
                fontWeight: FontWeight.w600,
                letterSpacing: 0.5,
              ),
            ),
            const SizedBox(height: 16),
            Row(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Text(
                  value,
                  style: const TextStyle(
                    fontSize: 40,
                    fontWeight: FontWeight.w700,
                    height: 1,
                  ),
                ),
                if (subtitle != null)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 4),
                    child: Text(
                      subtitle,
                      style: const TextStyle(
                        fontSize: 22,
                        color: Colors.grey,
                        fontWeight: FontWeight.w400,
                      ),
                    ),
                  ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildSmallStatCard({
    required String title,
    required String value,
    bool hasChart = false,
    IconData? icon,
    Color? color,
  }) {
    return Card(
      elevation: 2,
      shadowColor: Colors.black.withValues(alpha: 0.05),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
        side: BorderSide(color: Colors.grey.shade200, width: 1),
      ),
      child: Padding(
        padding: const EdgeInsets.all(18.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Text(
                    title,
                    style: const TextStyle(
                      fontSize: 11,
                      color: Colors.grey,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
                if (icon != null)
                  Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      color: (color ?? Colors.blue).withValues(alpha: 0.1),
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: Icon(icon, size: 16, color: color ?? Colors.blue),
                  ),
              ],
            ),
            const SizedBox(height: 12),
            Text(
              value,
              style: TextStyle(
                fontSize: 26,
                fontWeight: FontWeight.w700,
                color: color ?? Colors.black87,
              ),
            ),
            if (hasChart) ...[ 
              const SizedBox(height: 16),
              SizedBox(
                height: 50,
                child: CustomPaint(
                  painter: _MiniChartPainter(),
                  size: const Size(double.infinity, 50),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}

class _MiniChartPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = const Color(0xFF2196F3)
      ..strokeWidth = 2.5
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;

    // Add padding to avoid clipping
    final padding = 4.0;
    final chartHeight = size.height - (padding * 2);
    final chartWidth = size.width;

    final path = Path();
    path.moveTo(0, padding + chartHeight * 0.6);
    path.lineTo(chartWidth * 0.15, padding + chartHeight * 0.4);
    path.lineTo(chartWidth * 0.3, padding + chartHeight * 0.5);
    path.lineTo(chartWidth * 0.45, padding + chartHeight * 0.2);
    path.lineTo(chartWidth * 0.6, padding + chartHeight * 0.3);
    path.lineTo(chartWidth * 0.75, padding + chartHeight * 0.15);
    path.lineTo(chartWidth, padding + chartHeight * 0.05);

    canvas.drawPath(path, paint);
    
    // Add dots at each point
    final dotPaint = Paint()
      ..color = const Color(0xFF2196F3)
      ..style = PaintingStyle.fill;
    
    final dotRadius = 3.5;
    canvas.drawCircle(Offset(0, padding + chartHeight * 0.6), dotRadius, dotPaint);
    canvas.drawCircle(Offset(chartWidth * 0.15, padding + chartHeight * 0.4), dotRadius, dotPaint);
    canvas.drawCircle(Offset(chartWidth * 0.3, padding + chartHeight * 0.5), dotRadius, dotPaint);
    canvas.drawCircle(Offset(chartWidth * 0.45, padding + chartHeight * 0.2), dotRadius, dotPaint);
    canvas.drawCircle(Offset(chartWidth * 0.6, padding + chartHeight * 0.3), dotRadius, dotPaint);
    canvas.drawCircle(Offset(chartWidth * 0.75, padding + chartHeight * 0.15), dotRadius, dotPaint);
    canvas.drawCircle(Offset(chartWidth, padding + chartHeight * 0.05), dotRadius, dotPaint);
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
