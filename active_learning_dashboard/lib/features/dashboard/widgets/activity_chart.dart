import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

class ActivityChart extends StatelessWidget {
  final String title;
  final List<Map<String, dynamic>> data;
  
  const ActivityChart({
    super.key, 
    required this.title,
    this.data = const [],
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Padding(
          padding: const EdgeInsets.only(bottom: 12, left: 8, right: 8),
          child: Text(
            title,
            style: const TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.w600,
              color: Colors.grey,
              letterSpacing: 0.5,
            ),
          ),
        ),
        Expanded(
          child: Card(
            child: Padding(
              padding: const EdgeInsets.all(24.0),
              child: BarChart(
                BarChartData(
                  alignment: BarChartAlignment.spaceAround,
                  maxY: _getMaxY(),
                  barTouchData: BarTouchData(
                    enabled: true,
                    touchTooltipData: BarTouchTooltipData(
                      getTooltipColor: (group) => Colors.grey.shade700,
                    ),
                  ),
                  titlesData: FlTitlesData(
                    show: true,
                    bottomTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        getTitlesWidget: (value, meta) {
                          if (value.toInt() >= 0 && value.toInt() < data.length) {
                             final label = data[value.toInt()]['label'] ?? '';
                             // Show every nth label if too many
                             if (data.length > 12 && value.toInt() % 2 != 0) return const SizedBox();
                             
                             return Padding(
                               padding: const EdgeInsets.only(top: 8),
                               child: Text(
                                 label,
                                 style: const TextStyle(
                                   color: Colors.grey,
                                   fontSize: 10,
                                 ),
                               ),
                             );
                          }
                          return const Text('');
                        },
                        reservedSize: 30,
                      ),
                    ),
                    leftTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        reservedSize: 45, // Increased from 40 for larger numbers
                        interval: _getInterval(),
                        getTitlesWidget: (value, meta) {
                          if (value == 0) return const Text(''); // Hide 0 if desired, or keep
                          return Padding(
                            padding: const EdgeInsets.only(right: 8.0),
                            child: Text(
                              value.toInt().toString(),
                              style: const TextStyle(
                                color: Colors.grey,
                                fontSize: 10,
                              ),
                              textAlign: TextAlign.right,
                            ),
                          );
                        },
                      ),
                    ),
                    topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                    rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                  ),
                  gridData: FlGridData(
                    show: true,
                    drawVerticalLine: false,
                    horizontalInterval: _getInterval(),
                    getDrawingHorizontalLine: (value) {
                      return FlLine(
                        color: Colors.grey.shade200,
                        strokeWidth: 1,
                      );
                    },
                  ),
                  borderData: FlBorderData(show: false),
                 barGroups: _generateData(),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }

  double _getMaxY() {
    if (data.isEmpty) return 10;
    double max = 0;
    for (var item in data) {
      if ((item['value'] as num) > max) max = (item['value'] as num).toDouble();
    }
    return (max * 1.2).ceilToDouble(); // Add 20% padding
  }
  
  double _getInterval() {
    double max = _getMaxY();
    if (max == 0) return 1;
    
    // Target approximately 5 horizontal lines
    double targetInterval = max / 5;
    
    // Round to a nice number (1, 2, 5, 10, 20, 50, 100, etc.)
    if (targetInterval <= 1) return 1;
    if (targetInterval <= 2) return 2;
    if (targetInterval <= 5) return 5;
    
    // For larger numbers, find nearest significant magnitude
    int magnitude = 1;
    while (targetInterval >= 10) {
      targetInterval /= 10;
      magnitude *= 10;
    }
    
    double normalized = targetInterval;
    double interval;
    if (normalized <= 1) interval = 1;
    else if (normalized <= 2) interval = 2;
    else if (normalized <= 5) interval = 5;
    else interval = 10;
    
    return interval * magnitude;
  }

  List<BarChartGroupData> _generateData() {
    return List.generate(data.length, (index) {
      return BarChartGroupData(
        x: index,
        barRods: [
          BarChartRodData(
            toY: (data[index]['value'] as num).toDouble(),
            color: const Color(0xFF2196F3),
            width: 16,
            borderRadius: const BorderRadius.vertical(top: Radius.circular(2)),
          ),
        ],
      );
    });
  }
}
