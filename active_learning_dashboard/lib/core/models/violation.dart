import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';

class Violation {
  final int? id;
  final String cameraId;
  final int frameId;
  final DateTime timestamp;
  final String type;
  final String severity;
  final String description;
  final String? bbox;
  final double? confidence;
  final int? trackId;

  Violation({
    this.id,
    required this.cameraId,
    required this.frameId,
    required this.timestamp,
    required this.type,
    required this.severity,
    required this.description,
    this.bbox,
    this.confidence,
    this.trackId,
  });

  factory Violation.fromJson(Map<String, dynamic> json) {
    return Violation(
      id: json['id'],
      cameraId: json['camera_id'] ?? '',
      frameId: json['frame_id'] ?? 0,
      timestamp: DateTime.parse(json['timestamp'] ?? DateTime.now().toIso8601String()),
      type: json['type'] ?? '',
      severity: json['severity'] ?? 'LOW',
      description: json['description'] ?? '',
      bbox: json['bbox'],
      confidence: json['confidence']?.toDouble(),
      trackId: json['track_id'],
    );
  }

  Color getSeverityColor() {
    switch (severity.toUpperCase()) {
      case 'HIGH':
        return Colors.red;
      case 'MEDIUM':
        return Colors.orange;
      case 'LOW':
        return Colors.yellow;
      default:
        return Colors.grey;
    }
  }

  IconData getTypeIcon() {
    switch (type) {
      case 'NO_HELMET':
        return LucideIcons.hardHat;
      case 'NO_VEST':
        return LucideIcons.shirt;
      case 'NO_GLOVES':
        return LucideIcons.hand;
      case 'NO_SAFETY_BOOTS':
        return LucideIcons.footprints;
      case 'BENDING_TOO_LONG':
        return LucideIcons.activity;
      case 'PHONE_USAGE':
        return LucideIcons.smartphone;
      default:
        return LucideIcons.alertTriangle;
    }
  }
  
  String getTypeLabel() {
    switch (type) {
      case 'NO_HELMET':
        return 'No Helmet';
      case 'NO_VEST':
        return 'No Safety Vest';
      case 'NO_GLOVES':
        return 'No Gloves';
      case 'NO_SAFETY_BOOTS':
        return 'No Safety Boots';
      case 'BENDING_TOO_LONG':
        return 'Unsafe Posture';
      case 'PHONE_USAGE':
        return 'Phone Usage';
      default:
        return type;
    }
  }
}
