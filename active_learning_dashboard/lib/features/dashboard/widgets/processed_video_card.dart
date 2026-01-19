import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';
import 'video_player_widget.dart';
import 'frame_gallery_viewer.dart';

class ProcessedVideoCard extends StatefulWidget {
  final String videoId;
  final String videoUrl;
  final Map<String, dynamic> videoData;
  final String baseUrl;
  final VoidCallback? onDismiss;

  const ProcessedVideoCard({
    super.key,
    required this.videoId,
    required this.videoUrl,
    required this.videoData,
    required this.baseUrl,
    this.onDismiss,
  });

  @override
  State<ProcessedVideoCard> createState() => _ProcessedVideoCardState();
}

class _ProcessedVideoCardState extends State<ProcessedVideoCard> {
  bool _showFrames = false;

  @override
  Widget build(BuildContext context) {
    final violationsCount = widget.videoData['violations_count'] ?? 0;
    final totalFrames = widget.videoData['total_frames'] ?? 0;
    
    return Card(
      elevation: 4,
      margin: const EdgeInsets.only(bottom: 16),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Column(
        children: [
          // Header
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            decoration: BoxDecoration(
              color: Colors.purple.withOpacity(0.05),
              borderRadius: const BorderRadius.vertical(top: Radius.circular(12)),
            ),
            child: Row(
              children: [
                const Icon(LucideIcons.video, color: Colors.purple, size: 20),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    'Video ${widget.videoData['filename'] ?? widget.videoId.substring(0, 8)}',
                    style: const TextStyle(fontWeight: FontWeight.bold),
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
                // Stats Badges
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: Colors.red.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Row(
                    children: [
                      const Icon(LucideIcons.alertTriangle, size: 14, color: Colors.red),
                      const SizedBox(width: 4),
                      Text(
                        '$violationsCount',
                        style: const TextStyle(color: Colors.red, fontWeight: FontWeight.bold, fontSize: 12),
                      ),
                    ],
                  ),
                ),
                if (widget.onDismiss != null) ...[
                  const SizedBox(width: 8),
                  IconButton(
                    icon: const Icon(LucideIcons.trash2, size: 18, color: Colors.grey),
                    onPressed: widget.onDismiss,
                    tooltip: 'Delete Video',
                    padding: EdgeInsets.zero,
                    constraints: const BoxConstraints(),
                  ),
                ],
              ],
            ),
          ),
          
          // Tabs
          DefaultTabController(
            length: 2,
            child: Column(
              children: [
                const TabBar(
                  labelColor: Colors.purple,
                  unselectedLabelColor: Colors.grey,
                  indicatorSize: TabBarIndicatorSize.label,
                  tabs: [
                    Tab(icon: Icon(LucideIcons.play, size: 16), text: 'Video'),
                    Tab(icon: Icon(LucideIcons.grid, size: 16), text: 'Frames'),
                  ],
                ),
                // Reduced height container
                SizedBox(
                  height: 320, // Reduced from 450 to 320 for compactness
                  child: TabBarView(
                    children: [
                      // Video Player Tab
                      Padding(
                        padding: const EdgeInsets.all(8.0),
                        child: Column(
                          children: [
                            Expanded(
                              child: ClipRRect(
                                borderRadius: BorderRadius.circular(8),
                                child: VideoPlayerWidget(videoUrl: widget.videoUrl),
                              ),
                            ),
                            const SizedBox(height: 8),
                            // Download Button
                            ElevatedButton.icon(
                              onPressed: () async {
                                try {
                                  // Use url_launcher to open download link
                                  final Uri downloadUri = Uri.parse(widget.videoUrl);
                                  // For web/desktop, this will trigger browser download
                                  // You might need to add url_launcher package if not already added
                                  ScaffoldMessenger.of(context).showSnackBar(
                                    SnackBar(
                                      content: Text('Download started: ${widget.videoUrl}'),
                                      action: SnackBarAction(
                                        label: 'Open',
                                        onPressed: () {
                                          // Open in browser
                                          // launchUrl(downloadUri);
                                        },
                                      ),
                                    ),
                                  );
                                } catch (e) {
                                  ScaffoldMessenger.of(context).showSnackBar(
                                    SnackBar(content: Text('Download failed: $e')),
                                  );
                                }
                              },
                              icon: const Icon(LucideIcons.download, size: 16),
                              label: const Text('Download Video'),
                              style: ElevatedButton.styleFrom(
                                backgroundColor: Colors.green,
                                foregroundColor: Colors.white,
                              ),
                            ),
                          ],
                        ),
                      ),
                      // Frames Grid Tab
                      FrameGalleryViewer(
                        videoId: widget.videoId,
                        baseUrl: widget.baseUrl,
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  // Helper method removed as it's inline now for compactness
  void _showVideoDetails(BuildContext context) {}
}
