import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';
<<<<<<< HEAD

class MonitoringScreen extends StatelessWidget {
  const MonitoringScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(
              'Live Monitoring',
              style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            ElevatedButton.icon(
              onPressed: () {},
              icon: const Icon(LucideIcons.plus),
              label: const Text('Add Camera'),
            ),
          ],
        ),
        const SizedBox(height: 24),
        Expanded(
          child: GridView.builder(
            gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
              crossAxisCount: 3, // Responsive: 2 on tablet, 3 on desktop
              childAspectRatio: 16 / 9,
              crossAxisSpacing: 16,
              mainAxisSpacing: 16,
            ),
            itemCount: 6,
            itemBuilder: (context, index) {
              return _buildCameraFeed(context, index);
            },
          ),
        ),
      ],
    );
  }

  Widget _buildCameraFeed(BuildContext context, int index) {
=======
import '../../../core/services/monitoring_service.dart';
import '../../../core/services/video_upload_service.dart';
import '../../../core/models/camera.dart';
import '../widgets/network_image_stream.dart';
import '../widgets/video_upload_dialog.dart';
import '../widgets/processed_video_card.dart';
import '../widgets/camera_grid_item.dart';

class MonitoringScreen extends StatefulWidget {
  const MonitoringScreen({super.key});

  @override
  State<MonitoringScreen> createState() => _MonitoringScreenState();
}

class _MonitoringScreenState extends State<MonitoringScreen> {
  final MonitoringService _monitoringService = MonitoringService();
  final VideoUploadService _videoService = VideoUploadService();
  List<Camera> _cameras = [];
  List<Map<String, dynamic>> _processedVideos = [];
  bool _isLoading = true;
  bool _isLoadingVideos = true;
  String? _errorMessage;

  @override
  void initState() {
    super.initState();
    _loadCameras();
    _loadProcessedVideos();
  }

  Future<void> _loadProcessedVideos() async {
    setState(() {
      _isLoadingVideos = true;
    });

    try {
      final result = await _videoService.listVideos();
      if (result['success'] == true) {
        final videos = result['videos'] as List;
        // Show all videos to ensure they appear
        final processed = videos;
        setState(() {
          _processedVideos = processed.cast<Map<String, dynamic>>();
          _isLoadingVideos = false;
        });
      } else {
        setState(() {
          _isLoadingVideos = false;
        });
      }
    } catch (e) {
      setState(() {
        _isLoadingVideos = false;
      });
    }
  }

  Future<void> _loadCameras() async {
    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });

    try {
      final result = await _monitoringService.getCameras();
      if (result['success'] == true) {
        final camerasData = result['cameras'] as List;
        setState(() {
          _cameras = camerasData.map((c) => Camera.fromJson(c)).toList();
          _isLoading = false;
        });
      } else {
        setState(() {
          _errorMessage = result['message'] ?? 'Failed to load cameras';
          _isLoading = false;
        });
      }
    } catch (e) {
      setState(() {
        _errorMessage = 'Error: $e';
        _isLoading = false;
      });
    }
  }

  Future<void> _showAddCameraDialog() async {
    final cameraIdController = TextEditingController();
    final nameController = TextEditingController();
    final sourceController = TextEditingController(text: '0');
    final fpsController = TextEditingController(text: '25');

    return showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Add New Camera'),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                controller: cameraIdController,
                decoration: const InputDecoration(
                  labelText: 'Camera ID',
                  hintText: 'cam01',
                ),
              ),
              const SizedBox(height: 16),
              TextField(
                controller: nameController,
                decoration: const InputDecoration(
                  labelText: 'Camera Name',
                  hintText: 'Main Entrance',
                ),
              ),
              const SizedBox(height: 16),
              TextField(
                controller: sourceController,
                decoration: const InputDecoration(
                  labelText: 'Source',
                  hintText: '0 for webcam, or RTSP URL',
                ),
              ),
              const SizedBox(height: 16),
              TextField(
                controller: fpsController,
                decoration: const InputDecoration(
                  labelText: 'FPS',
                  hintText: '25',
                ),
                keyboardType: TextInputType.number,
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Cancel'),
          ),
          FilledButton(
            onPressed: () async {
              final cameraId = cameraIdController.text.trim();
              final name = nameController.text.trim();
              final source = sourceController.text.trim();
              final fps = int.tryParse(fpsController.text.trim()) ?? 25;

              if (cameraId.isEmpty || source.isEmpty) {
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(content: Text('Please fill all required fields')),
                );
                return;
              }

              Navigator.pop(context);

              if (!context.mounted) return;

              final result = await _monitoringService.addCamera(
                cameraId: cameraId,
                name: name.isEmpty ? cameraId : name,
                source: source,
                fps: fps,
              );

              if (!context.mounted) return;

              if (result['success'] == true) {
                ScaffoldMessenger.of(context).showSnackBar(
                  SnackBar(content: Text(result['message'] ?? 'Camera added'), backgroundColor: Colors.green),
                );
                _loadCameras();
              } else {
                ScaffoldMessenger.of(context).showSnackBar(
                  SnackBar(content: Text(result['message'] ?? 'Failed'), backgroundColor: Colors.red),
                );
              }
            },
            child: const Text('Add'),
          ),
        ],
      ),
    );
  }

  Future<void> _showUploadVideoDialog() async {
    return showDialog(
      context: context,
      barrierDismissible: false,
      builder: (context) => VideoUploadDialog(
        onVideoProcessed: () {
          // Refresh the videos list when processing completes
          _loadProcessedVideos();
        },
      ),
    );
  }

  Future<void> _toggleCamera(Camera camera) async {
    final isActive = camera.isActive;
    final result = isActive
        ? await _monitoringService.stopCamera(camera.id)
        : await _monitoringService.startCamera(camera.id);

    if (mounted) {
      if (result['success'] == true) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(isActive ? 'Camera stopped' : 'Camera started'),
            backgroundColor: Colors.green,
          ),
        );
        _loadCameras();
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(result['message'] ?? 'Failed'), backgroundColor: Colors.red),
        );
      }
    }
  }

  Future<void> _removeVideo(String videoId) async {
    // Optimistic UI update
    setState(() {
      _processedVideos.removeWhere((v) => v['video_id'] == videoId);
    });

    // Give time for the video player to dispose and release the server file handle
    await Future.delayed(const Duration(seconds: 1));

    try {
      final result = await _videoService.deleteVideo(videoId);
      
      if (result['success'] == true) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Video deleted permanently')),
          );
        }
      } else {
        // Revert if failed (optional, but good UX)
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Failed to delete: ${result['message']}')),
          );
          _loadProcessedVideos(); // Reload to restore
        }
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error deleting video: $e')),
        );
        _loadProcessedVideos();
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Live Monitoring Header
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'Live Monitoring',
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
              ),
              Row(
                children: [
                  IconButton(
                    onPressed: _loadCameras,
                    icon: const Icon(LucideIcons.refreshCw),
                    tooltip: 'Refresh',
                  ),
                  const SizedBox(width: 8),
                  ElevatedButton.icon(
                    onPressed: _showUploadVideoDialog,
                    icon: const Icon(LucideIcons.upload),
                    label: const Text('Upload Video'),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.purple,
                      foregroundColor: Colors.white,
                    ),
                  ),
                  const SizedBox(width: 8),
                  ElevatedButton.icon(
                    onPressed: _showAddCameraDialog,
                    icon: const Icon(LucideIcons.plus),
                    label: const Text('Add Camera'),
                  ),
                ],
              ),
            ],
          ),
          const SizedBox(height: 24),

          // Camera Grid
          if (_isLoading)
            const Center(child: Padding(padding: EdgeInsets.all(32), child: CircularProgressIndicator()))
          else if (_errorMessage != null)
            Center(
              child: Padding(
                padding: const EdgeInsets.all(32),
                child: Column(
                  children: [
                    const Icon(Icons.error_outline, size: 64, color: Colors.red),
                    const SizedBox(height: 16),
                    Text(_errorMessage!, style: const TextStyle(color: Colors.red)),
                    const SizedBox(height: 16),
                    ElevatedButton(onPressed: _loadCameras, child: const Text('Retry')),
                  ],
                ),
              ),
            )
          else if (_cameras.isEmpty)
            Container(
              height: 200,
              alignment: Alignment.center,
              decoration: BoxDecoration(
                color: Colors.grey[100],
                borderRadius: BorderRadius.circular(16),
                border: Border.all(color: Colors.grey[300]!),
              ),
              child: const Text('No active cameras. Add one to start monitoring.'),
            )
          else
            GridView.builder(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: 3,
                childAspectRatio: 16 / 9,
                crossAxisSpacing: 16,
                mainAxisSpacing: 16,
              ),
              itemCount: _cameras.length,
              itemBuilder: (context, index) {
                return _buildCameraFeed(context, _cameras[index]);
              },
            ),

          // Processed Videos Section
          if (_processedVideos.isNotEmpty) ...[
            const SizedBox(height: 32),
            const Divider(),
            const SizedBox(height: 32),
            Text(
              'Processed Videos',
              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 16),
            ListView.builder(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              itemCount: _processedVideos.length,
              itemBuilder: (context, index) {
                final video = _processedVideos[index];
                final videoId = video['video_id'];
                
                if (videoId == null) return const SizedBox.shrink();
                
                return ProcessedVideoCard(
                  key: ValueKey(videoId),
                  videoId: videoId,
                  videoUrl: _videoService.getProcessedVideoUrl(videoId),
                  videoData: video,
                  baseUrl: _videoService.baseUrl,
                  onDismiss: () => _removeVideo(videoId),
                );
              },
            ),
          ],
          
          const SizedBox(height: 32),
        ],
      ),
    );
  }

  Widget _buildCameraFeed(BuildContext context, Camera camera) {
    final feedUrl = _monitoringService.getCameraFeedUrl(camera.id);
    
>>>>>>> origin/dashboard-final-integration
    return Card(
      clipBehavior: Clip.antiAlias,
      child: Stack(
        fit: StackFit.expand,
        children: [
<<<<<<< HEAD
          // Simulated Feed
          Container(
            color: Colors.black87,
            child: Center(
              child: Icon(LucideIcons.camera, size: 48, color: Colors.white.withOpacity(0.2)),
            ),
          ),
          // Overlay Info
=======
          // Camera feed
          if (camera.isActive)
            NetworkImageStream(
              imageUrl: feedUrl,
              fit: BoxFit.cover,
            )
          else
            Container(
              color: Colors.black87,
              child: Center(
                child: Icon(LucideIcons.camera, size: 48, color: Colors.white.withOpacity(0.2)),
              ),
            ),
          
          // Camera ID overlay
>>>>>>> origin/dashboard-final-integration
          Positioned(
            top: 8,
            left: 8,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: BoxDecoration(
                color: Colors.black.withOpacity(0.6),
                borderRadius: BorderRadius.circular(4),
              ),
              child: Text(
<<<<<<< HEAD
                'CAM-0${index + 1}',
=======
                camera.id.toUpperCase(),
>>>>>>> origin/dashboard-final-integration
                style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold),
              ),
            ),
          ),
<<<<<<< HEAD
          // Status Indicator
=======
          
          // Status indicator
>>>>>>> origin/dashboard-final-integration
          Positioned(
            top: 8,
            right: 8,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: BoxDecoration(
<<<<<<< HEAD
                color: Colors.red.withOpacity(0.8), // Recording
                borderRadius: BorderRadius.circular(4),
              ),
              child: const Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.circle, size: 8, color: Colors.white),
                  SizedBox(width: 4),
                  Text('REC', style: TextStyle(color: Colors.white, fontSize: 10)),
=======
                color: camera.isActive ? Colors.red.withOpacity(0.8) : Colors.grey.withOpacity(0.8),
                borderRadius: BorderRadius.circular(4),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(
                    camera.isActive ? Icons.circle : Icons.pause_circle,
                    size: 8,
                    color: Colors.white,
                  ),
                  const SizedBox(width: 4),
                  Text(
                    camera.isActive ? 'LIVE' : 'OFF',
                    style: const TextStyle(color: Colors.white, fontSize: 10),
                  ),
>>>>>>> origin/dashboard-final-integration
                ],
              ),
            ),
          ),
<<<<<<< HEAD
          // Simulated Bounding Box (Randomly placed)
          if (index % 2 == 0)
            Positioned(
              left: 50,
              top: 40,
              child: Container(
                width: 60,
                height: 120,
                decoration: BoxDecoration(
                  border: Border.all(color: Colors.green, width: 2),
                ),
                child: const Align(
                  alignment: Alignment.topCenter,
                  child: Text(
                    'Person 98%',
                    style: TextStyle(color: Colors.green, fontSize: 10, backgroundColor: Colors.black54),
                  ),
                ),
              ),
            ),
=======
          
          // Control buttons overlay
          Positioned(
            bottom: 0,
            left: 0,
            right: 0,
            child: Container(
              color: Colors.black.withOpacity(0.6),
              padding: const EdgeInsets.all(8),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  IconButton(
                    icon: Icon(
                      camera.isActive ? LucideIcons.pause : LucideIcons.play,
                      color: Colors.white,
                      size: 20,
                    ),
                    onPressed: () => _toggleCamera(camera),
                    tooltip: camera.isActive ? 'Stop' : 'Start',
                  ),
                  const SizedBox(width: 8),
                  IconButton(
                    icon: const Icon(LucideIcons.maximize2, color: Colors.white, size: 20),
                    onPressed: () {
                      // TODO: Full screen view
                    },
                    tooltip: 'Fullscreen',
                  ),
                ],
              ),
            ),
          ),
>>>>>>> origin/dashboard-final-integration
        ],
      ),
    );
  }
}
