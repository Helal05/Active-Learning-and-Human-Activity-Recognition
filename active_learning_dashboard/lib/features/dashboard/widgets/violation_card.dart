import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';
import '../../../core/models/violation.dart';
import 'package:timeago/timeago.dart' as timeago;

class ViolationCard extends StatelessWidget {
  final Violation violation;
  final VoidCallback? onTap;

  const ViolationCard({
    super.key,
    required this.violation,
    this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final severityColor = violation.getSeverityColor();
    final icon = violation.getTypeIcon();
    final label = violation.getTypeLabel();

    return Card(
      elevation: 2,
      margin: const EdgeInsets.symmetric(vertical: 8, horizontal: 16),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Header Row
              Row(
                children: [
                  // Icon
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: severityColor.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Icon(
                      icon,
                      color: severityColor,
                      size: 28,
                    ),
                  ),
                  const SizedBox(width: 12),
                  
                  // Type & Severity
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          label,
                          style: const TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Row(
                          children: [
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 8,
                                vertical: 4,
                              ),
                              decoration: BoxDecoration(
                                color: severityColor,
                                borderRadius: BorderRadius.circular(4),
                              ),
                              child: Text(
                                violation.severity,
                                style: const TextStyle(
                                  color: Colors.white,
                                  fontSize: 12,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                  
                  // Time ago
                  Text(
                    timeago.format(violation.timestamp),
                    style: TextStyle(
                      color: Colors.grey[600],
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
              
              const SizedBox(height: 12),
              const Divider(),
              const SizedBox(height: 8),
              
              // Details Row
              Row(
                children: [
                  _buildDetailItem(
                    Icons.videocam,
                    'Camera ${violation.cameraId}',
                  ),
                  const SizedBox(width: 16),
                  _buildDetailItem(
                    Icons.movie,
                    'Frame ${violation.frameId}',
                  ),
                  if (violation.trackId != null) ...[
                    const SizedBox(width: 16),
                    _buildDetailItem(
                      Icons.person,
                      'Worker #${violation.trackId}',
                    ),
                  ],
                ],
              ),
              
              // Confidence & VLM
              if (violation.confidence != null || violation.trackId != null) ...[
                const SizedBox(height: 12),
                Row(
                  children: [
                    if (violation.confidence != null) ...[
                      const Icon(Icons.bolt, size: 16, color: Colors.orange),
                      const SizedBox(width: 4),
                      Text(
                        '${(violation.confidence! * 100).toStringAsFixed(0)}% Confidence',
                        style: TextStyle(
                          color: Colors.grey[700],
                          fontSize: 13,
                        ),
                      ),
                    ],
                    const Spacer(),
                    // VLM Verified badge (if applicable)
                    if (['NO_GLOVES', 'NO_SAFETY_BOOTS'].contains(violation.type))
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 8,
                          vertical: 4,
                        ),
                        decoration: BoxDecoration(
                          color: Colors.purple.withOpacity(0.1),
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(color: Colors.purple),
                        ),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            const Icon(
                              Icons.verified,
                              size: 14,
                              color: Colors.purple,
                            ),
                            const SizedBox(width: 4),
                            Text(
                              'AI Verified',
                              style: TextStyle(
                                color: Colors.purple[700],
                                fontSize: 11,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                          ],
                        ),
                      ),
                  ],
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildDetailItem(IconData icon, String text) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 14, color: Colors.grey[600]),
        const SizedBox(width: 4),
        Text(
          text,
          style: TextStyle(
            color: Colors.grey[700],
            fontSize: 13,
          ),
        ),
      ],
    );
  }
}
