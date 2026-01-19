import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';
import '../../../core/services/reports_service.dart';
import '../widgets/safety_score_gauge.dart';

class ReportsScreen extends StatefulWidget {
  const ReportsScreen({super.key});

  @override
  State<ReportsScreen> createState() => _ReportsScreenState();
}

class _ReportsScreenState extends State<ReportsScreen> {
  final ReportsService _reportsService = ReportsService();
  Map<String, dynamic>? _latestReport;
  bool _isLoading = true;
  String? _errorMessage;

  @override
  void initState() {
    super.initState();
    _loadLatestReport();
  }

  Future<void> _loadLatestReport() async {
    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });

    try {
      final result = await _reportsService.getLatestReport();
      
      if (mounted) {
        if (result['success'] == true && result['report'] != null) {
          setState(() {
            _latestReport = result['report'];
            _isLoading = false;
          });
        } else {
          setState(() {
            _errorMessage = 'No reports available yet';
            _isLoading = false;
          });
        }
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _errorMessage = 'Error loading report: $e';
          _isLoading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  'AI Safety Reports',
                  style: Theme.of(context).textTheme.headlineLarge?.copyWith(
                        fontWeight: FontWeight.w300,
                        letterSpacing: -0.5,
                        fontSize: 42,
                      ),
                ),
                Row(
                  children: [
                    IconButton(
                      onPressed: _loadLatestReport,
                      icon: const Icon(LucideIcons.refreshCw),
                      tooltip: 'Refresh',
                    ),
                    const SizedBox(width: 8),
                    ElevatedButton.icon(
                      onPressed: () async {
                        // Generate new report
                        setState(() => _isLoading = true);
                        await _reportsService.generateReport();
                        await _loadLatestReport();
                      },
                      icon: const Icon(LucideIcons.fileText),
                      label: const Text('Generate New Report'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.purple,
                        foregroundColor: Colors.white,
                      ),
                    ),
                  ],
                ),
              ],
            ),
            const SizedBox(height: 32),
            
            // Content
            Expanded(
              child: _buildContent(),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildContent() {
    if (_isLoading) {
      return const Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            CircularProgressIndicator(),
            SizedBox(height: 16),
            Text('Loading report...'),
          ],
        ),
      );
    }

    if (_errorMessage != null) {
      return Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.info_outline, size: 64, color: Colors.grey),
            const SizedBox(height: 16),
            Text(
              _errorMessage!,
              style: const TextStyle(color: Colors.grey, fontSize: 16),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 24),
            ElevatedButton.icon(
              onPressed: () async {
                // Generate first report
                setState(() => _isLoading = true);
                await _reportsService.generateReport();
                await _loadLatestReport();
              },
              icon: const Icon(LucideIcons.plus),
              label: const Text('Generate First Report'),
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.purple,
                foregroundColor: Colors.white,
              ),
            ),
          ],
        ),
      );
    }

    final report = _latestReport!;
    final reportText = report['report_text'] as String;
    
    // Extract safety score from report text
    int safetyScore = 67; // Default
    final scoreMatch = RegExp(r'SAFETY SCORE:\s*(\d+)/100').firstMatch(reportText);
    if (scoreMatch != null) {
      safetyScore = int.parse(scoreMatch.group(1)!);
    }

    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // Safety Score Section (Fixed width)
        Container(
          width: 300,
          child: Card(
            elevation: 2,
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Text(
                    'SAFETY SCORE',
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.bold,
                      letterSpacing: 1,
                      color: Colors.grey,
                    ),
                  ),
                  const SizedBox(height: 24),
                  SafetyScoreGauge(score: safetyScore),
                  const SizedBox(height: 24),
                  const Divider(),
                  const SizedBox(height: 16),
                  _buildInfoRow('Violations', '${report['violation_count'] ?? 0}'),
                  const SizedBox(height: 12),
                  _buildInfoRow(
                    'Generated',
                    _formatTimestamp(report['timestamp'] ?? report['created_at']),
                  ),
                ],
              ),
            ),
          ),
        ),
        const SizedBox(width: 24),
        
        // Report Content Section (Expandable)
        Expanded(
          child: Card(
            elevation: 2,
            child: Padding(
              padding: const EdgeInsets.all(32),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.purple.withOpacity(0.1),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: const Icon(
                          LucideIcons.fileText,
                          color: Colors.purple,
                          size: 24,
                        ),
                      ),
                      const SizedBox(width: 16),
                      const Text(
                        'AI-Generated Safety Analysis',
                        style: TextStyle(
                          fontSize: 24,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 24),
                  const Divider(),
                  const SizedBox(height: 24),
                  
                  // Report text
                  Flexible(
                    child: SingleChildScrollView(
                      child: SelectableText(
                        _cleanReportText(reportText),
                        style: const TextStyle(
                          fontSize: 15,
                          height: 1.6,
                          color: Colors.black87,
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildInfoRow(String label, String value) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(
          label,
          style: const TextStyle(
            color: Colors.grey,
            fontSize: 14,
          ),
        ),
        Text(
          value,
          style: const TextStyle(
            fontWeight: FontWeight.bold,
            fontSize: 14,
          ),
        ),
      ],
    );
  }

  String _formatTimestamp(dynamic timestamp) {
    if (timestamp == null) return 'N/A';
    try {
      DateTime dt;
      if (timestamp is num) {
        // Handle Unix timestamp (seconds)
        dt = DateTime.fromMillisecondsSinceEpoch((timestamp * 1000).toInt());
      } else {
        // Try parsing string
        dt = DateTime.parse(timestamp.toString());
      }
      
      final now = DateTime.now();
      final diff = now.difference(dt);
      
      if (diff.inSeconds < 60) {
        return 'Just now';
      } else if (diff.inMinutes < 60) {
        return '${diff.inMinutes}m ago';
      } else if (diff.inHours < 24) {
        return '${diff.inHours}h ago';
      } else {
        return '${diff.inDays}d ago';
      }
    } catch (e) {
      return 'N/A';
    }
  }

  String _cleanReportText(String text) {
    // Remove safety score line (already shown in gauge)
    text = text.replaceAll(RegExp(r'🔒\s*\*\*SAFETY SCORE:.*?\*\*\s*'), '');
    
    // Convert markdown-style headers
    text = text.replaceAll('##', '\n');
    text = text.replaceAll('**', '');
    
    return text.trim();
  }
}
