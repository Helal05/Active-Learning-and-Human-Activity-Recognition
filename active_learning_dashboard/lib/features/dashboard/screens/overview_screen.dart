import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';
import '../widgets/stat_card.dart';
import '../widgets/activity_chart.dart';
import '../../../core/services/violations_service.dart';
import '../../../core/services/system_service.dart';
import '../../../core/models/violation_stats.dart';
import '../../../core/models/system_status.dart';

class OverviewScreen extends StatefulWidget {
  const OverviewScreen({super.key});

  @override
  State<OverviewScreen> createState() => _OverviewScreenState();
}

class _OverviewScreenState extends State<OverviewScreen> {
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

    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Large Title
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
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              _buildDropdown('Timeframe', selectedTimeframe, (value) {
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
              }),
            ],
          ),
          const SizedBox(height: 32),
          // Top Stats Row
          Row(
            children: [
              Expanded(
                child: _buildLargeStatCard(
                  title: 'ACTIVE CAMERAS',
                  value: '${status.activeCameras}',
                  subtitle: '/${status.totalCameras}',
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildLargeStatCard(
                  title: 'Total Violations',
                  value: '${stats.total}',
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildLargeStatCard(
                  title: 'Last Hour',
                  value: '${status.violationsLastHour}',
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          // Violation Metrics Row
          Row(
            children: [
              Expanded(
                child: _buildSmallStatCard(
                  title: 'High Severity',
                  value: '${stats.bySeverity['HIGH'] ?? 0}',
                  hasChart: false,
                  icon: LucideIcons.alertTriangle,
                  color: Colors.red,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildSmallStatCard(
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
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          // PPE Stats Row (New!)
          Row(
            children: [
              Expanded(
                child: _buildSmallStatCard(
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
            ],
          ),
          const SizedBox(height: 24),
          // Info Card: View All Violations
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              gradient: LinearGradient(
                colors: [Colors.blue.shade50, Colors.purple.shade50],
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
              ),
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: Colors.blue.shade200, width: 1),
            ),
            child: Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: Colors.blue.shade100,
                    borderRadius: BorderRadius.circular(10),
                  ),
                  child: const Icon(
                    LucideIcons.info,
                    color: Colors.blue,
                    size: 24,
                  ),
                ),
                const SizedBox(width: 16),
                const Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Want to see all violation types?',
                        style: TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                          color: Colors.black87,
                        ),
                      ),
                      SizedBox(height: 4),
                      Text(
                        'Visit the "Violation Details" screen from the sidebar to view comprehensive breakdown of all 12+ violation types including PPE violations, behavioral issues, and safety hazards.',
                        style: TextStyle(
                          fontSize: 13,
                          color: Colors.black54,
                        ),
                      ),
                    ],
                  ),
                ),
                const Icon(
                  LucideIcons.arrowRight,
                  color: Colors.blue,
                  size: 20,
                ),
              ],
            ),
          ),
          const SizedBox(height: 32),
          // Charts Section
          Row(
            children: [
              Expanded(
                child: SizedBox(
                  height: 350,
                  child: ActivityChart(
                    title: 'SAFETY VIOLATIONS (${selectedTimeframe})',
                    data: _chartData,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          Row(
            children: [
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
    
    Map<String, List<String>> options = {
      'Timeframe': ['Last Hour', '24 Hours', 'Last Week', 'Last Month'],
      'People': ['All', 'Active Workers', 'Supervisors', 'Trainees'],
      'Topic': ['All', 'Safety', 'Productivity', 'Attendance'],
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
          ],
        ),
      ),
    );
  }
}
