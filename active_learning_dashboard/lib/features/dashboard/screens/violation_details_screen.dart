import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';
import '../../../core/models/violation_detail.dart';
import '../../../core/services/violations_service.dart';
import '../widgets/violation_category_card.dart';

class ViolationDetailsScreen extends StatefulWidget {
  const ViolationDetailsScreen({super.key});

  @override
  State<ViolationDetailsScreen> createState() => _ViolationDetailsScreenState();
}

class _ViolationDetailsScreenState extends State<ViolationDetailsScreen> {
  final ViolationsService _violationsService = ViolationsService();
  
  Map<String, int> _violationCounts = {};
  bool _isLoading = true;
  String? _errorMessage;
  
  String selectedTimeframe = '24 Hours';
  ViolationCategory? selectedCategory;
  String searchQuery = '';
  
  @override
  void initState() {
    super.initState();
    _loadData();
  }

  Future<void> _loadData() async {
    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });

    try {
      int hours = _getHoursFromTimeframe(selectedTimeframe);
      
      final statsResult = await _violationsService.getDetailedViolationStats(
        hours: hours,
      );

      if (mounted) {
        if (statsResult['success'] == true) {
          final stats = statsResult['stats'];
          final byType = stats['by_type'] as Map<String, dynamic>? ?? {};
          
          setState(() {
            _violationCounts = byType.map((key, value) => MapEntry(key, value as int));
            _isLoading = false;
          });
        } else {
          setState(() {
            _errorMessage = 'Failed to load violation data';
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

  int _getHoursFromTimeframe(String timeframe) {
    switch (timeframe) {
      case 'Last Hour':
        return 1;
      case '24 Hours':
        return 24;
      case 'Last Week':
        return 168;
      case 'Last Month':
        return 720;
      default:
        return 24;
    }
  }

  List<ViolationDetail> _getFilteredViolations() {
    var violations = ViolationDetail.allViolations;
    
    // Filter by category
    if (selectedCategory != null) {
      violations = violations.where((v) => v.category == selectedCategory).toList();
    }
    
    // Filter by search query
    if (searchQuery.isNotEmpty) {
      violations = violations.where((v) {
        return v.displayName.toLowerCase().contains(searchQuery.toLowerCase()) ||
               v.description.toLowerCase().contains(searchQuery.toLowerCase());
      }).toList();
    }
    
    return violations;
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Violation Details',
                    style: Theme.of(context).textTheme.headlineLarge?.copyWith(
                          fontWeight: FontWeight.w300,
                          letterSpacing: -0.5,
                          fontSize: 42,
                        ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Comprehensive breakdown of all safety violations',
                    style: TextStyle(
                      fontSize: 16,
                      color: Colors.grey[600],
                    ),
                  ),
                ],
              ),
              IconButton(
                onPressed: _loadData,
                icon: const Icon(LucideIcons.refreshCw),
                tooltip: 'Refresh',
              ),
            ],
          ),
          
          const SizedBox(height: 24),
          
          // Filters Row
          Row(
            children: [
              // Timeframe Filter
              _buildDropdown(
                label: 'Timeframe',
                value: selectedTimeframe,
                items: ['Last Hour', '24 Hours', 'Last Week', 'Last Month'],
                onChanged: (value) {
                  if (value != null) {
                    setState(() {
                      selectedTimeframe = value;
                      _loadData();
                    });
                  }
                },
              ),
              
              const SizedBox(width: 16),
              
              // Category Filter
              _buildDropdown(
                label: 'Category',
                value: selectedCategory == null ? 'All' : _getCategoryDisplayName(selectedCategory!),
                items: [
                  'All',
                  'PPE Violations',
                  'Behavioral Violations',
                  'Safety Hazards',
                ],
                onChanged: (value) {
                  setState(() {
                    if (value == 'All') {
                      selectedCategory = null;
                    } else if (value == 'PPE Violations') {
                      selectedCategory = ViolationCategory.ppe;
                    } else if (value == 'Behavioral Violations') {
                      selectedCategory = ViolationCategory.behavioral;
                    } else if (value == 'Safety Hazards') {
                      selectedCategory = ViolationCategory.safetyHazards;
                    }
                  });
                },
              ),
              
              const SizedBox(width: 16),
              
              // Search Bar
              Expanded(
                child: Container(
                  height: 45,
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  decoration: BoxDecoration(
                    border: Border.all(color: Colors.grey.shade300),
                    borderRadius: BorderRadius.circular(8),
                    color: Colors.white,
                  ),
                  child: Row(
                    children: [
                      Icon(LucideIcons.search, size: 18, color: Colors.grey[600]),
                      const SizedBox(width: 12),
                      Expanded(
                        child: TextField(
                          decoration: const InputDecoration(
                            hintText: 'Search violations...',
                            border: InputBorder.none,
                          ),
                          onChanged: (value) {
                            setState(() {
                              searchQuery = value;
                            });
                          },
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
          
          const SizedBox(height: 32),
          
          // Content
          if (_isLoading)
            const Center(
              child: Padding(
                padding: EdgeInsets.all(64),
                child: CircularProgressIndicator(),
              ),
            )
          else if (_errorMessage != null)
            Center(
              child: Padding(
                padding: const EdgeInsets.all(64),
                child: Column(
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
              ),
            )
          else
            _buildContent(),
        ],
      ),
    );
  }

  Widget _buildContent() {
    final filteredViolations = _getFilteredViolations();
    
    // Group by category
    final ppeViolations = filteredViolations.where((v) => v.category == ViolationCategory.ppe).toList();
    final behavioralViolations = filteredViolations.where((v) => v.category == ViolationCategory.behavioral).toList();
    final safetyHazards = filteredViolations.where((v) => v.category == ViolationCategory.safetyHazards).toList();
    
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // Summary Cards
        _buildSummaryRow(),
        
        const SizedBox(height: 32),
        
        // PPE Violations Section
        if (ppeViolations.isNotEmpty) ...[
          _buildCategoryHeader(
            title: 'PPE Violations',
            icon: ViolationDetail.getCategoryIcon(ViolationCategory.ppe),
            color: ViolationDetail.getCategoryColor(ViolationCategory.ppe),
            count: ppeViolations.length,
          ),
          const SizedBox(height: 16),
          _buildViolationGrid(ppeViolations),
          const SizedBox(height: 32),
        ],
        
        // Behavioral Violations Section
        if (behavioralViolations.isNotEmpty) ...[
          _buildCategoryHeader(
            title: 'Behavioral Violations',
            icon: ViolationDetail.getCategoryIcon(ViolationCategory.behavioral),
            color: ViolationDetail.getCategoryColor(ViolationCategory.behavioral),
            count: behavioralViolations.length,
          ),
          const SizedBox(height: 16),
          _buildViolationGrid(behavioralViolations),
          const SizedBox(height: 32),
        ],
        
        // Safety Hazards Section
        if (safetyHazards.isNotEmpty) ...[
          _buildCategoryHeader(
            title: 'Safety Hazards',
            icon: ViolationDetail.getCategoryIcon(ViolationCategory.safetyHazards),
            color: ViolationDetail.getCategoryColor(ViolationCategory.safetyHazards),
            count: safetyHazards.length,
          ),
          const SizedBox(height: 16),
          _buildViolationGrid(safetyHazards),
        ],
      ],
    );
  }

  Widget _buildSummaryRow() {
    final total = _violationCounts.values.fold(0, (sum, count) => sum + count);
    final highSeverity = ViolationDetail.allViolations
        .where((v) => v.severity == 'HIGH')
        .map((v) => _violationCounts[v.apiKey] ?? 0)
        .fold(0, (sum, count) => sum + count);
    final categories = _violationCounts.keys.length;
    
    return Row(
      children: [
        Expanded(
          child: _buildSummaryCard(
            title: 'Total Violations',
            value: total.toString(),
            icon: LucideIcons.alertTriangle,
            color: Colors.blue,
          ),
        ),
        const SizedBox(width: 16),
        Expanded(
          child: _buildSummaryCard(
            title: 'High Severity',
            value: highSeverity.toString(),
            icon: LucideIcons.alertOctagon,
            color: Colors.red,
          ),
        ),
        const SizedBox(width: 16),
        Expanded(
          child: _buildSummaryCard(
            title: 'Active Types',
            value: categories.toString(),
            icon: LucideIcons.layers,
            color: Colors.purple,
          ),
        ),
      ],
    );
  }

  Widget _buildSummaryCard({
    required String title,
    required String value,
    required IconData icon,
    required Color color,
  }) {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Row(
          children: [
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: color.withOpacity(0.1),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Icon(icon, color: color, size: 24),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: TextStyle(
                      fontSize: 12,
                      color: Colors.grey[600],
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    value,
                    style: TextStyle(
                      fontSize: 28,
                      fontWeight: FontWeight.bold,
                      color: color,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildCategoryHeader({
    required String title,
    required IconData icon,
    required Color color,
    required int count,
  }) {
    return Row(
      children: [
        Container(
          padding: const EdgeInsets.all(10),
          decoration: BoxDecoration(
            color: color.withOpacity(0.1),
            borderRadius: BorderRadius.circular(10),
          ),
          child: Icon(icon, color: color, size: 20),
        ),
        const SizedBox(width: 12),
        Text(
          title,
          style: const TextStyle(
            fontSize: 20,
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(width: 8),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
          decoration: BoxDecoration(
            color: Colors.grey[200],
            borderRadius: BorderRadius.circular(12),
          ),
          child: Text(
            '$count types',
            style: TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.w600,
              color: Colors.grey[700],
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildViolationGrid(List<ViolationDetail> violations) {
    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 4,
        childAspectRatio: 1.2,
        crossAxisSpacing: 16,
        mainAxisSpacing: 16,
      ),
      itemCount: violations.length,
      itemBuilder: (context, index) {
        final violation = violations[index];
        final count = _violationCounts[violation.apiKey] ?? 0;
        
        return ViolationCategoryCard(
          violation: violation,
          count: count,
          onTap: () {
            // TODO: Show detailed view for this violation type
            _showViolationDetails(violation);
          },
        );
      },
    );
  }

  Widget _buildDropdown({
    required String label,
    required String value,
    required List<String> items,
    required Function(String?) onChanged,
  }) {
    return PopupMenuButton<String>(
      offset: const Offset(0, 45),
      color: Theme.of(context).cardColor,
      elevation: 8,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      itemBuilder: (context) {
        return items.map((item) {
          final isSelected = item == value;
          return PopupMenuItem<String>(
            value: item,
            child: Row(
              children: [
                Icon(
                  isSelected ? Icons.check : Icons.check,
                  size: 16,
                  color: isSelected ? const Color(0xFF2196F3) : Colors.transparent,
                ),
                const SizedBox(width: 12),
                Text(
                  item,
                  style: TextStyle(
                    fontWeight: isSelected ? FontWeight.w600 : FontWeight.normal,
                    color: isSelected ? const Color(0xFF2196F3) : null,
                  ),
                ),
              ],
            ),
          );
        }).toList();
      },
      onSelected: onChanged,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
        decoration: BoxDecoration(
          border: Border.all(color: Colors.grey.shade300),
          borderRadius: BorderRadius.circular(8),
          color: Colors.white,
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              '$label: $value',
              style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w500),
            ),
            const SizedBox(width: 8),
            const Icon(Icons.arrow_drop_down, size: 20),
          ],
        ),
      ),
    );
  }

  String _getCategoryDisplayName(ViolationCategory category) {
    return ViolationDetail.getCategoryName(category);
  }

  void _showViolationDetails(ViolationDetail violation) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Row(
          children: [
            Icon(violation.icon, color: violation.color),
            const SizedBox(width: 12),
            Text(violation.displayName),
          ],
        ),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Description',
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
            Text(violation.description),
            const SizedBox(height: 16),
            Text(
              'Severity: ${violation.severity}',
              style: TextStyle(
                fontWeight: FontWeight.bold,
                color: _getSeverityColor(violation.severity),
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'Total Count: ${_violationCounts[violation.apiKey] ?? 0}',
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Close'),
          ),
        ],
      ),
    );
  }

  Color _getSeverityColor(String severity) {
    switch (severity.toUpperCase()) {
      case 'HIGH':
        return Colors.red;
      case 'MEDIUM':
        return Colors.orange;
      case 'LOW':
        return Colors.amber;
      default:
        return Colors.grey;
    }
  }
}
