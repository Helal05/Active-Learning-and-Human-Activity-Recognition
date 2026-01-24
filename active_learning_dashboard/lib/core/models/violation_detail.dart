import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';

/// Comprehensive violation type enumeration
enum ViolationType {
  // PPE Violations
  noHelmet,
  noVest,
  noGloves,
  noSafetyBoots,
  noGoggles,
  noMask,
  noFaceShield,
  noEarProtection,
  noHarness,
  
  // Behavioral Violations
  phoneUsage,
  bendingTooLong,
  
  // Safety Hazards
  forkliftProximity,
  
  // Unknown/Other
  unknown,
}

/// Violation category grouping
enum ViolationCategory {
  ppe,
  behavioral,
  safetyHazards,
  unknown,
}

/// Violation detail configuration
class ViolationDetail {
  final ViolationType type;
  final String displayName;
  final String description;
  final ViolationCategory category;
  final String severity;
  final IconData icon;
  final Color color;
  final String apiKey; // Key used in backend API

  const ViolationDetail({
    required this.type,
    required this.displayName,
    required this.description,
    required this.category,
    required this.severity,
    required this.icon,
    required this.color,
    required this.apiKey,
  });

  /// Get all violation configurations
  static List<ViolationDetail> get allViolations => [
    // PPE Violations
    ViolationDetail(
      type: ViolationType.noHelmet,
      displayName: 'No Helmet',
      description: 'Worker not wearing safety helmet/hard hat',
      category: ViolationCategory.ppe,
      severity: 'HIGH',
      icon: LucideIcons.hardHat,
      color: Colors.red,
      apiKey: 'NO_HELMET',
    ),
    ViolationDetail(
      type: ViolationType.noVest,
      displayName: 'No Safety Vest',
      description: 'Worker not wearing high-visibility safety vest',
      category: ViolationCategory.ppe,
      severity: 'MEDIUM',
      icon: LucideIcons.shirt,
      color: Colors.orange,
      apiKey: 'NO_VEST',
    ),
    ViolationDetail(
      type: ViolationType.noGloves,
      displayName: 'No Gloves',
      description: 'Worker not wearing safety gloves',
      category: ViolationCategory.ppe,
      severity: 'MEDIUM',
      icon: LucideIcons.hand,
      color: Colors.purple,
      apiKey: 'NO_GLOVES',
    ),
    ViolationDetail(
      type: ViolationType.noSafetyBoots,
      displayName: 'No Safety Boots',
      description: 'Worker not wearing steel-toe safety boots',
      category: ViolationCategory.ppe,
      severity: 'MEDIUM',
      icon: LucideIcons.footprints,
      color: Colors.deepPurple,
      apiKey: 'NO_SAFETY_BOOTS',
    ),
    ViolationDetail(
      type: ViolationType.noGoggles,
      displayName: 'No Goggles',
      description: 'Worker not wearing safety goggles/eye protection',
      category: ViolationCategory.ppe,
      severity: 'MEDIUM',
      icon: LucideIcons.glasses,
      color: Colors.blue,
      apiKey: 'NO_GOGGLES',
    ),
    ViolationDetail(
      type: ViolationType.noMask,
      displayName: 'No Mask',
      description: 'Worker not wearing face mask/respirator',
      category: ViolationCategory.ppe,
      severity: 'MEDIUM',
      icon: LucideIcons.wind,
      color: Colors.cyan,
      apiKey: 'NO_MASK',
    ),
    ViolationDetail(
      type: ViolationType.noFaceShield,
      displayName: 'No Face Shield',
      description: 'Worker not wearing face shield',
      category: ViolationCategory.ppe,
      severity: 'MEDIUM',
      icon: LucideIcons.shield,
      color: Colors.teal,
      apiKey: 'NO_FACE_SHIELD',
    ),
    ViolationDetail(
      type: ViolationType.noEarProtection,
      displayName: 'No Ear Protection',
      description: 'Worker not wearing ear plugs/muffs',
      category: ViolationCategory.ppe,
      severity: 'LOW',
      icon: LucideIcons.volume2,
      color: Colors.lightBlue,
      apiKey: 'NO_EAR_PROTECTION',
    ),
    ViolationDetail(
      type: ViolationType.noHarness,
      displayName: 'No Safety Harness',
      description: 'Worker not wearing safety harness at height',
      category: ViolationCategory.ppe,
      severity: 'HIGH',
      icon: LucideIcons.link,
      color: Colors.redAccent,
      apiKey: 'NO_HARNESS',
    ),
    
    // Behavioral Violations
    ViolationDetail(
      type: ViolationType.phoneUsage,
      displayName: 'Phone Usage',
      description: 'Worker using cell phone in work area',
      category: ViolationCategory.behavioral,
      severity: 'MEDIUM',
      icon: LucideIcons.smartphone,
      color: Colors.indigo,
      apiKey: 'PHONE_USAGE',
    ),
    ViolationDetail(
      type: ViolationType.bendingTooLong,
      displayName: 'Bending Too Long',
      description: 'Worker maintaining unsafe bending posture',
      category: ViolationCategory.behavioral,
      severity: 'MEDIUM',
      icon: LucideIcons.activity,
      color: Colors.amber,
      apiKey: 'BENDING_TOO_LONG',
    ),
    
    // Safety Hazards
    ViolationDetail(
      type: ViolationType.forkliftProximity,
      displayName: 'Forklift Proximity',
      description: 'Worker dangerously close to forklift',
      category: ViolationCategory.safetyHazards,
      severity: 'HIGH',
      icon: LucideIcons.truck,
      color: Colors.deepOrange,
      apiKey: 'FORKLIFT_PROXIMITY',
    ),
  ];

  /// Get violation detail by API key
  static ViolationDetail? fromApiKey(String apiKey) {
    try {
      return allViolations.firstWhere(
        (v) => v.apiKey == apiKey,
        orElse: () => ViolationDetail(
          type: ViolationType.unknown,
          displayName: apiKey,
          description: 'Unknown violation type',
          category: ViolationCategory.unknown,
          severity: 'MEDIUM',
          icon: LucideIcons.alertTriangle,
          color: Colors.grey,
          apiKey: apiKey,
        ),
      );
    } catch (e) {
      return null;
    }
  }

  /// Get violations by category
  static List<ViolationDetail> getByCategory(ViolationCategory category) {
    return allViolations.where((v) => v.category == category).toList();
  }

  /// Get category display name
  static String getCategoryName(ViolationCategory category) {
    switch (category) {
      case ViolationCategory.ppe:
        return 'PPE Violations';
      case ViolationCategory.behavioral:
        return 'Behavioral Violations';
      case ViolationCategory.safetyHazards:
        return 'Safety Hazards';
      case ViolationCategory.unknown:
        return 'Unknown';
    }
  }

  /// Get category icon
  static IconData getCategoryIcon(ViolationCategory category) {
    switch (category) {
      case ViolationCategory.ppe:
        return LucideIcons.shield;
      case ViolationCategory.behavioral:
        return LucideIcons.users;
      case ViolationCategory.safetyHazards:
        return LucideIcons.alertTriangle;
      case ViolationCategory.unknown:
        return LucideIcons.helpCircle;
    }
  }

  /// Get category color
  static Color getCategoryColor(ViolationCategory category) {
    switch (category) {
      case ViolationCategory.ppe:
        return Colors.blue;
      case ViolationCategory.behavioral:
        return Colors.orange;
      case ViolationCategory.safetyHazards:
        return Colors.red;
      case ViolationCategory.unknown:
        return Colors.grey;
    }
  }
}
