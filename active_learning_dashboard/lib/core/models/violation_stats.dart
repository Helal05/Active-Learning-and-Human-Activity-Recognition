class ViolationStats {
  final int total;
  final Map<String, int> byType;
  final Map<String, int> bySeverity;
  final Map<String, int> byCamera;
  final int timeframeHours;

  ViolationStats({
    required this.total,
    required this.byType,
    required this.bySeverity,
    required this.byCamera,
    required this.timeframeHours,
  });

  factory ViolationStats.fromJson(Map<String, dynamic> json) {
    return ViolationStats(
      total: json['total'] as int? ?? 0,
      byType: Map<String, int>.from(json['by_type'] as Map? ?? {}),
      bySeverity: Map<String, int>.from(json['by_severity'] as Map? ?? {}),
      byCamera: Map<String, int>.from(json['by_camera'] as Map? ?? {}),
      timeframeHours: json['timeframe_hours'] as int? ?? 24,
    );
  }
}
