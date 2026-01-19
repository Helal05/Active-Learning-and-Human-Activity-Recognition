import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

class ActivityChart extends StatelessWidget {
  final String title;
<<<<<<< HEAD
  
  const ActivityChart({super.key, required this.title});
=======
  final List<Map<String, dynamic>> data;
  
  const ActivityChart({
    super.key, 
    required this.title,
    this.data = const [],
  });
>>>>>>> origin/dashboard-final-integration

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
<<<<<<< HEAD
        // Title and Dropdown outside the card
        Padding(
          padding: const EdgeInsets.only(bottom: 12, left: 8, right: 8),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                title,
                style: const TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.w600,
                  color: Colors.grey,
                  letterSpacing: 0.5,
                ),
              ),
              _buildMonthDropdown(),
            ],
          ),
        ),
        // Chart Card
=======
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
>>>>>>> origin/dashboard-final-integration
        Expanded(
          child: Card(
            child: Padding(
              padding: const EdgeInsets.all(24.0),
              child: BarChart(
                BarChartData(
                  alignment: BarChartAlignment.spaceAround,
<<<<<<< HEAD
                  maxY: 400,
=======
                  maxY: _getMaxY(),
>>>>>>> origin/dashboard-final-integration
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
<<<<<<< HEAD
                          const months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
                          if (value.toInt() >= 0 && value.toInt() < months.length) {
                            return Padding(
                              padding: const EdgeInsets.only(top: 8),
                              child: Text(
                                months[value.toInt()],
                                style: const TextStyle(
                                  color: Colors.grey,
                                  fontSize: 10,
                                ),
                              ),
                            );
=======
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
>>>>>>> origin/dashboard-final-integration
                          }
                          return const Text('');
                        },
                        reservedSize: 30,
                      ),
                    ),
                    leftTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
<<<<<<< HEAD
                        reservedSize: 40,
                        interval: 100,
                        getTitlesWidget: (value, meta) {
                          return Text(
                            value.toInt().toString(),
                            style: const TextStyle(
                              color: Colors.grey,
                              fontSize: 10,
=======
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
>>>>>>> origin/dashboard-final-integration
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
<<<<<<< HEAD
                    horizontalInterval: 100,
=======
                    horizontalInterval: _getInterval(),
>>>>>>> origin/dashboard-final-integration
                    getDrawingHorizontalLine: (value) {
                      return FlLine(
                        color: Colors.grey.shade200,
                        strokeWidth: 1,
                      );
                    },
                  ),
                  borderData: FlBorderData(show: false),
<<<<<<< HEAD
                  barGroups: _generateMonthlyData(),
=======
                 barGroups: _generateData(),
>>>>>>> origin/dashboard-final-integration
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }

<<<<<<< HEAD
  Widget _buildMonthDropdown() {
    return PopupMenuButton<String>(
      offset: const Offset(0, 40),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      itemBuilder: (context) {
        final months = ['Month', 'January', 'February', 'March', 'April', 'May', 'June', 
                        'July', 'August', 'September', 'October', 'November', 'December'];
        return months.map((month) {
          return PopupMenuItem<String>(
            value: month,
            child: Row(
              children: [
                if (month == 'Month')
                  const Icon(Icons.check, size: 16, color: Color(0xFF2196F3))
                else
                  const SizedBox(width: 16),
                const SizedBox(width: 8),
                Text(
                  month,
                  style: TextStyle(
                    fontSize: 14,
                    fontWeight: month == 'Month' ? FontWeight.w600 : FontWeight.normal,
                    color: month == 'Month' ? const Color(0xFF2196F3) : Colors.black87,
                  ),
                ),
              ],
            ),
          );
        }).toList();
      },
      onSelected: (value) {
        print('Selected month: $value');
      },
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
        decoration: BoxDecoration(
          border: Border.all(color: Colors.grey.shade300),
          borderRadius: BorderRadius.circular(8),
          color: Colors.white,
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              'Month',
              style: TextStyle(
                fontSize: 11,
                color: Colors.grey.shade700,
                fontWeight: FontWeight.w500,
              ),
            ),
            const SizedBox(width: 4),
            Icon(Icons.arrow_drop_down, size: 18, color: Colors.grey.shade600),
          ],
        ),
      ),
    );
  }

  List<BarChartGroupData> _generateMonthlyData() {
    // Sample data matching the reference image pattern
    final values = [120, 150, 220, 280, 240, 320, 280, 350, 320, 380, 400, 450];
    return List.generate(12, (index) {
=======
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
>>>>>>> origin/dashboard-final-integration
      return BarChartGroupData(
        x: index,
        barRods: [
          BarChartRodData(
<<<<<<< HEAD
            toY: values[index].toDouble(),
            color: const Color(0xFF2196F3), // Blue
=======
            toY: (data[index]['value'] as num).toDouble(),
            color: const Color(0xFF2196F3),
>>>>>>> origin/dashboard-final-integration
            width: 16,
            borderRadius: const BorderRadius.vertical(top: Radius.circular(2)),
          ),
        ],
      );
    });
  }
}
