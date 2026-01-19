class Camera {
  final String id;
  final String source;
  final int fps;
  final bool isActive;
  final double? lastFrameTime;

  Camera({
    required this.id,
    required this.source,
    required this.fps,
    required this.isActive,
    this.lastFrameTime,
  });

  factory Camera.fromJson(Map<String, dynamic> json) {
    return Camera(
      id: json['id'] as String,
      source: json['source'] as String,
      fps: json['fps'] as int? ?? 25,
      isActive: json['is_active'] as bool? ?? false,
      lastFrameTime: json['last_frame_time'] as double?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'source': source,
      'fps': fps,
      'is_active': isActive,
      'last_frame_time': lastFrameTime,
    };
  }
}
