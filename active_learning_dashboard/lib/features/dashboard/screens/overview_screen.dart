import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';
import '../widgets/stat_card.dart';
import '../widgets/activity_chart.dart';
<<<<<<< HEAD
=======
import '../../../core/services/violations_service.dart';
import '../../../core/services/system_service.dart';
import '../../../core/models/violation_stats.dart';
import '../../../core/models/system_status.dart';
>>>>>>> origin/dashboard-final-integration

class OverviewScreen extends StatefulWidget {
  const OverviewScreen({super.key});

  @override
  State<OverviewScreen> createState() => _OverviewScreenState();
}

class _OverviewScreenState extends State<OverviewScreen> {
<<<<<<< HEAD
  String selectedTimeframe = 'All-time';
  String selectedPeople = 'All';
  String selectedTopic = 'All';

  @override
  Widget build(BuildContext context) {
=======
  final ViolationsService _violationsService = ViolationsService();
  final SystemService _systemService = SystemService();
  
  ViolationStats? _stats;
  SystemStatus? _systemStatus;
  bool _isLoading = true;
  String? _errorMessage;

  String selectedTimeframe = '24 Hours';
  String selectedPeople = 'All';
  String selectedTopic = 'All';

  List<Map<String, dynamic>> _chartData = [];
  List<Map<String, dynamic>> _prodChartData = [];
  List<Map<String, dynamic>> _attendanceChartData = [];

  @override
  void initState() {
    super.initState();
    _loadData();
    // Auto-refresh every 30 seconds
    Future.delayed(const Duration(seconds: 30), () {
      if (mounted) _loadData();
    });
  }

  Future<void> _loadData() async {
    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });

    try {
      // Map timeframe to hours
      int hours = 24;
      if (selectedTimeframe == 'Last Hour') hours = 1;
      else if (selectedTimeframe == '24 Hours') hours = 24;
      else if (selectedTimeframe == 'Last Week') hours = 168; // 7 * 24
      else if (selectedTimeframe == 'Last Month') hours = 720; // 30 * 24

      final statsResult = await _violationsService.getViolationStats(
        hours: hours,
        topic: selectedTopic,
        people: selectedPeople,
      );
      
      // Fetch Production Stats (Productivity Topic)
      final prodResult = await _violationsService.getViolationStats(
        hours: hours,
        topic: 'Productivity',
      );

      // Fetch Attendance Stats
      final attendanceResult = await _violationsService.getAttendanceStats(hours: hours);

      final statusResult = await _systemService.getSystemStatus();

      if (mounted) {
        if (statsResult['success'] == true && statusResult['success'] == true) {
          setState(() {
            _stats = ViolationStats.fromJson(statsResult['stats']);
            _systemStatus = SystemStatus.fromJson(statusResult['status']);
            
            // Safety Chart Data
            if (statsResult['stats']['chart_data'] != null) {
              _chartData = List<Map<String, dynamic>>.from(statsResult['stats']['chart_data']);
            } else {
              _chartData = [];
            }
            
            // Production Chart Data
            if (prodResult['success'] == true && prodResult['stats']['chart_data'] != null) {
              _prodChartData = List<Map<String, dynamic>>.from(prodResult['stats']['chart_data']);
            } else {
              _prodChartData = [];
            }
            
            // Attendance Chart Data
            _attendanceChartData = attendanceResult;
            
            _isLoading = false;
          });
        } else {
          setState(() {
            _errorMessage = 'Failed to load data';
            _isLoading = false;
          });
        }
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _errorMessage = 'Error: $e';
          _isLoading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading && _stats == null) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_errorMessage != null && _stats == null) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline, size: 64, color: Colors.red),
            const SizedBox(height: 16),
            Text(_errorMessage!),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _loadData,
              child: const Text('Retry'),
            ),
          ],
        ),
      );
    }

    final stats = _stats!;
    final status = _systemStatus!;

>>>>>>> origin/dashboard-final-integration
    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Large Title
<<<<<<< HEAD
          Text(
            'Dashboard',
            style: Theme.of(context).textTheme.headlineLarge?.copyWith(
              fontWeight: FontWeight.w300,
              letterSpacing: -0.5,
              fontSize: 42,
            ),
=======
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'Dashboard',
                style: Theme.of(context).textTheme.headlineLarge?.copyWith(
                      fontWeight: FontWeight.w300,
                      letterSpacing: -0.5,
                      fontSize: 42,
                    ),
              ),
              IconButton(
                icon: const Icon(LucideIcons.refreshCw),
                onPressed: _loadData,
                tooltip: 'Refresh',
              ),
            ],
>>>>>>> origin/dashboard-final-integration
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              _buildDropdown('Timeframe', selectedTimeframe, (value) {
<<<<<<< HEAD
                setState(() => selectedTimeframe = value);
              }),
              const SizedBox(width: 16),
              _buildDropdown('People', selectedPeople, (value) {
                setState(() => selectedPeople = value);
              }),
              const SizedBox(width: 16),
              _buildDropdown('Topic', selectedTopic, (value) {
                setState(() => selectedTopic = value);
=======
                setState(() {
                  selectedTimeframe = value;
                  _loadData();
                });
              }),
              const SizedBox(width: 16),
              _buildDropdown('People', selectedPeople, (value) {
                setState(() {
                  selectedPeople = value;
                  _loadData();
                });
              }),
              const SizedBox(width: 16),
              _buildDropdown('Topic', selectedTopic, (value) {
                setState(() {
                  selectedTopic = value;
                  _loadData();
                });
>>>>>>> origin/dashboard-final-integration
              }),
            ],
          ),
          const SizedBox(height: 32),
          // Top Stats Row
          Row(
            children: [
              Expanded(
                child: _buildLargeStatCard(
<<<<<<< HEAD
                  title: 'ACTIVE WORKERS',
                  value: '67',
                  subtitle: '/80',
=======
                  title: 'ACTIVE CAMERAS',
                  value: '${status.activeCameras}',
                  subtitle: '/${status.totalCameras}',
>>>>>>> origin/dashboard-final-integration
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildLargeStatCard(
<<<<<<< HEAD
                  title: 'Produced Items/mo',
                  value: '2734',
=======
                  title: 'Total Violations',
                  value: '${stats.total}',
>>>>>>> origin/dashboard-final-integration
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildLargeStatCard(
<<<<<<< HEAD
                  title: 'Av. Work Hours/week',
                  value: '40h 38m',
=======
                  title: 'Last Hour',
                  value: '${status.violationsLastHour}',
>>>>>>> origin/dashboard-final-integration
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
<<<<<<< HEAD
          // Active Learning Metrics Row
=======
          // Violation Metrics Row
>>>>>>> origin/dashboard-final-integration
          Row(
            children: [
              Expanded(
                child: _buildSmallStatCard(
<<<<<<< HEAD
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
=======
                  title: 'High Severity',
                  value: '${stats.bySeverity['HIGH'] ?? 0}',
>>>>>>> origin/dashboard-final-integration
                  hasChart: false,
                  icon: LucideIcons.alertTriangle,
                  color: Colors.red,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
<<<<<<< HEAD
                  title: 'Response Time',
                  value: '1.2s',
                  hasChart: false,
                  icon: LucideIcons.zap,
                  color: Colors.green,
=======
                  title: 'Medium Severity',
                  value: '${stats.bySeverity['MEDIUM'] ?? 0}',
                  hasChart: false,
                  icon: LucideIcons.alertCircle,
                  color: Colors.orange,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'No Helmet',
                  value: '${stats.byType['NO_HELMET'] ?? 0}',
                  hasChart: false,
                  icon: LucideIcons.hardHat,
                  color: Colors.purple,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'No Vest',
                  value: '${stats.byType['NO_VEST'] ?? 0}',
                  hasChart: false,
                  icon: LucideIcons.shirt,
                  color: Colors.blue,
>>>>>>> origin/dashboard-final-integration
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
<<<<<<< HEAD
          // Second Stats Row
=======
          // PPE Stats Row (New!)
>>>>>>> origin/dashboard-final-integration
          Row(
            children: [
              Expanded(
                child: _buildSmallStatCard(
<<<<<<< HEAD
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
=======
                  title: 'No Gloves',
                  value: '${stats.byType['NO_GLOVES'] ?? 0}',
                  hasChart: false,
                  icon: LucideIcons.hand,
                  color: Colors.purple,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'No Safety Boots',
                  value: '${stats.byType['NO_SAFETY_BOOTS'] ?? 0}',
                  hasChart: false,
                  icon: LucideIcons.footprints,
                  color: Colors.deepPurple,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'Bending Too Long',
                  value: '${stats.byType['BENDING_TOO_LONG'] ?? 0}',
                  hasChart: false,
                  icon: LucideIcons.activity,
                  color: Colors.teal,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'AI Agent',
                  value: status.ollamaAvailable ? 'Active' : 'Offline',
                  hasChart: false,
                  icon: LucideIcons.cpu,
                  color: status.ollamaAvailable ? Colors.green : Colors.grey,
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          // System Stats Row
          Row(
            children: [
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'Recent Alerts',
                  value: '${status.recentViolationsCount}',
                  hasChart: false,
                  icon: LucideIcons.bell,
                  color: Colors.amber,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'Bending Too Long',
                  value: '${stats.byType['BENDING_TOO_LONG'] ?? 0}',
                  hasChart: false,
                  icon: LucideIcons.activity,
                  color: Colors.teal,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
                  title: 'Phone Usage',
                  value: '${stats.byType['PHONE_USAGE'] ?? 0}',
                  hasChart: false,
                  icon: LucideIcons.smartphone,
                  color: Colors.indigo,
                ),
              ),
>>>>>>> origin/dashboard-final-integration
            ],
          ),
          const SizedBox(height: 32),
          // Charts Section
<<<<<<< HEAD
          const Row(
=======
          Row(
>>>>>>> origin/dashboard-final-integration
            children: [
              Expanded(
                child: SizedBox(
                  height: 350,
<<<<<<< HEAD
                  child: ActivityChart(title: 'SAFETY'),
=======
                  child: ActivityChart(
                    title: 'SAFETY VIOLATIONS (${selectedTimeframe})',
                    data: _chartData,
                  ),
>>>>>>> origin/dashboard-final-integration
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          Row(
            children: [
<<<<<<< HEAD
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
=======
              Expanded(
                child: SizedBox(
                  height: 350,
                  child: ActivityChart(
                    title: 'PRODUCTION EFFECTIVENESS',
                    data: _prodChartData,
                  ),
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: SizedBox(
                  height: 350,
                  child: ActivityChart(
                    title: 'ON TIME ATTENDANCE (Active Workers)',
                    data: _attendanceChartData,
                  ),
>>>>>>> origin/dashboard-final-integration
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
    
<<<<<<< HEAD
    // Define options for each dropdown type
    Map<String, List<String>> options = {
      'Timeframe': ['All-time', 'Today', 'This Week', 'This Month', 'Last Month', 'Last 3 Months'],
      'People': ['All', 'Active Workers', 'Supervisors', 'Trainees', 'Inactive'],
      'Topic': ['All', 'Safety', 'Productivity', 'Attendance', 'Training'],
=======
    Map<String, List<String>> options = {
      'Timeframe': ['Last Hour', '24 Hours', 'Last Week', 'Last Month'],
      'People': ['All', 'Active Workers', 'Supervisors', 'Trainees'],
      'Topic': ['All', 'Safety', 'Productivity', 'Attendance'],
>>>>>>> origin/dashboard-final-integration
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
<<<<<<< HEAD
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
=======
>>>>>>> origin/dashboard-final-integration
          ],
        ),
      ),
    );
  }
}
<<<<<<< HEAD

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
=======
>>>>>>> origin/dashboard-final-integration
