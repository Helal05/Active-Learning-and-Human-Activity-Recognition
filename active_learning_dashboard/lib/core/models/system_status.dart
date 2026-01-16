class SystemStatus {
  final int totalCameras;
  final int activeCameras;
  final int recentViolationsCount;
  final int violationsLastHour;
  final bool ollamaAvailable;
  final String timestamp;

  SystemStatus({
    required this.totalCameras,
    required this.activeCameras,
    required this.recentViolationsCount,
    required this.violationsLastHour,
    required this.ollamaAvailable,
    required this.timestamp,
  });

  factory SystemStatus.fromJson(Map<String, dynamic> json) {
    return SystemStatus(
      totalCameras: json['total_cameras'] as int? ?? 0,
      activeCameras: json['active_cameras'] as int? ?? 0,
      recentViolationsCount: json['recent_violations_count'] as int? ?? 0,
      violationsLastHour: json['violations_last_hour'] as int? ?? 0,
      ollamaAvailable: json['ollama_available'] as bool? ?? false,
      timestamp: json['timestamp'] as String? ?? '',
    );
  }
}
