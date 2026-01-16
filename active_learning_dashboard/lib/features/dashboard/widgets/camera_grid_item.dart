import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';
import 'processed_video_card.dart';
import 'network_image_stream.dart';

class CameraGridItem extends StatelessWidget {
  final dynamic item;
  final String baseUrl;
  final VoidCallback? onStop;
  final VoidCallback? onStart;

  const CameraGridItem({
    super.key,
    required this.item,
    required this.baseUrl,
    this.onStop,
    this.onStart,
  });

  bool get isCamera => item is Map && item.containsKey('camera_id');
  bool get isProcessedVideo => item is Map && item.containsKey('video_id');

  @override
  Widget build(BuildContext context) {
    if (isProcessedVideo) {
      return _buildVideoCard(context);
    } else {
      return _buildCameraCard(context);
    }
  }

  Widget _buildVideoCard(BuildContext context) {
    final videoId = item['video_id'];
    final filename = item['filename'];
    
    return Card(
      elevation: 3,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      clipBehavior: Clip.antiAlias,
      child: Stack(
        children: [
          // Video thumbnail/player trigger
          Container(
            color: Colors.purple.shade900,
            child: Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Container(
                    padding: const EdgeInsets.all(20),
                    decoration: BoxDecoration(
                      color: Colors.purple.withOpacity(0.3),
                      shape: BoxShape.circle,
                    ),
                    child: const Icon(
                      LucideIcons.video,
                      size: 48,
                      color: Colors.white,
                    ),
                  ),
                  const SizedBox(height: 12),
                  const Text(
                    'Processed Video',
                    style: TextStyle(
                      color: Colors.white,
                      fontSize: 14,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'Click to view',
                    style: TextStyle(
                      color: Colors.white.withOpacity(0.7),
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),
          ),
          
          // Overlay header
          Positioned(
            top: 0,
            left: 0,
            right: 0,
            child: Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    Colors.black.withOpacity(0.7),
                    Colors.transparent,
                  ],
                ),
              ),
              child: Row(
                children: [
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                    decoration: BoxDecoration(
                      color: Colors.purple,
                      borderRadius: BorderRadius.circular(4),
                    ),
                    child: const Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Icon(LucideIcons.checkCircle, size: 12, color: Colors.white),
                        SizedBox(width: 4),
                        Text(
                          'PROCESSED',
                          style: TextStyle(
                            color: Colors.white,
                            fontSize: 10,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ],
                    ),
                  ),
                  const Spacer(),
                  Text(
                    videoId.substring(0, 8),
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),
          ),
          
          // Click to expand
          Material(
            color: Colors.transparent,
            child: InkWell(
              onTap: () => _showVideoDialog(context, videoId),
              child: Container(),
            ),
          ),
        ],
      ),
    );
  }

  void _showVideoDialog(BuildContext context, String videoId) {
    showDialog(
      context: context,
      builder: (context) => Dialog(
        backgroundColor: Colors.transparent,
        insetPadding: const EdgeInsets.all(20),
        child: Container(
          constraints: const BoxConstraints(maxWidth: 1200, maxHeight: 800),
          child: ProcessedVideoCard(
            videoId: videoId,
            videoUrl: '$baseUrl/api/videos/$videoId/download',
            videoData: {
              'total_frames': 0,
              'violations_count': 0,
              'uploaded_at': DateTime.now().toString(),
            },
            baseUrl: baseUrl,
          ),
        ),
      ),
    );
  }

  Widget _buildCameraCard(BuildContext context) {
    final cameraId = item['camera_id'];
    final name = item['name'] ?? 'Camera $cameraId';
    final status = item['status'] ?? 'offline';
    final isActive = status == 'active';
    
    return Card(
      elevation: 3,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      clipBehavior: Clip.antiAlias,
      child: Stack(
        children: [
          // Camera feed or placeholder
          isActive
              ? NetworkImageStream(
                  imageUrl: '$baseUrl/api/cameras/$cameraId/stream',
                )
              : Container(
                  color: Colors.grey[900],
                  child: const Center(
                    child: Icon(
                      LucideIcons.cameraOff,
                      size: 64,
                      color: Colors.grey,
                    ),
                  ),
                ),
          
          // Overlay
          Positioned(
            top: 0,
            left: 0,
            right: 0,
            child: Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    Colors.black.withOpacity(0.7),
                    Colors.transparent,
                  ],
                ),
              ),
              child: Row(
                children: [
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                    decoration: BoxDecoration(
                      color: isActive ? Colors.green : Colors.red,
                      borderRadius: BorderRadius.circular(4),
                    ),
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Icon(
                          isActive ? LucideIcons.circle : LucideIcons.alertCircle,
                          size: 8,
                          color: Colors.white,
                        ),
                        const SizedBox(width: 4),
                        Text(
                          isActive ? 'LIVE' : 'OFF',
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 10,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ],
                    ),
                  ),
                  const Spacer(),
                  // Fullscreen button
                  if (isActive)
                    Material(
                      color: Colors.transparent,
                      child: InkWell(
                        onTap: () {
                          // Show fullscreen dialog
                          showDialog(
                            context: context,
                            builder: (context) => Dialog(
                              backgroundColor: Colors.transparent,
                              insetPadding: const EdgeInsets.all(0),
                              child: Stack(
                                children: [
                                  SizedBox.expand(
                                    child: NetworkImageStream(
                                      imageUrl: '$baseUrl/api/cameras/$cameraId/stream',
                                      fit: BoxFit.contain,
                                    ),
                                  ),
                                  Positioned(
                                    top: 10,
                                    right: 10,
                                    child: IconButton(
                                      icon: const Icon(LucideIcons.x, color: Colors.white, size: 30),
                                      onPressed: () => Navigator.pop(context),
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          );
                        },
                        borderRadius: BorderRadius.circular(20),
                        child: const Padding(
                          padding: EdgeInsets.all(8.0), // Increased padding for better touch target
                          child: Icon(
                            LucideIcons.maximize,
                            color: Colors.white,
                            size: 20, // Slightly larger icon
                          ),
                        ),
                      ),
                    ),
                  const SizedBox(width: 8),
                  Text(
                    cameraId,
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 14,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ],
              ),
            ),
          ),
          
          // Bottom controls
          Positioned(
            bottom: 0,
            left: 0,
            right: 0,
            child: Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.bottomCenter,
                  end: Alignment.topCenter,
                  colors: [
                    Colors.black.withOpacity(0.8),
                    Colors.transparent,
                  ],
                ),
              ),
              child: Row(
                children: [
                  Expanded(
                    child: Text(
                      name,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 14,
                      ),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                  if (isActive && onStop != null)
                    IconButton(
                      onPressed: onStop,
                      icon: const Icon(LucideIcons.square, size: 18),
                      color: Colors.white,
                      tooltip: 'Stop',
                    )
                  else if (!isActive && onStart != null)
                    IconButton(
                      onPressed: onStart,
                      icon: const Icon(LucideIcons.play, size: 18),
                      color: Colors.white,
                      tooltip: 'Start',
                    ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
