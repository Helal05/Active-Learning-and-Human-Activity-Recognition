import 'dart:io';
import 'package:flutter/material.dart';
import 'package:file_picker/file_picker.dart';
import 'package:lucide_icons/lucide_icons.dart';
import '../../../core/services/video_upload_service.dart';
import 'video_player_widget.dart';
import 'frame_gallery_viewer.dart';

class VideoUploadDialog extends StatefulWidget {
  final VoidCallback? onVideoProcessed;
  
  const VideoUploadDialog({super.key, this.onVideoProcessed});

  @override
  State<VideoUploadDialog> createState() => _VideoUploadDialogState();
}

class _VideoUploadDialogState extends State<VideoUploadDialog> {
  final VideoUploadService _uploadService = VideoUploadService();
  
  File? _selectedFile;
  String? _videoId;
  bool _isUploading = false;
  bool _isProcessing = false;
  bool _isCancelled = false;
  double _uploadProgress = 0.0;
  String? _errorMessage;
  Map<String, dynamic>? _processResult;

  Future<void> _pickVideo() async {
    try {
      FilePickerResult? result = await FilePicker.platform.pickFiles(
        type: FileType.video,
        allowMultiple: false,
      );

      if (result != null && result.files.single.path != null) {
        setState(() {
          _selectedFile = File(result.files.single.path!);
          _errorMessage = null;
        });
      }
    } catch (e) {
      setState(() {
        _errorMessage = 'Error picking file: $e';
      });
    }
  }

  void _cancelProcessing() {
    setState(() {
      _isCancelled = true;
      _isUploading = false;
      _isProcessing = false;
      _errorMessage = 'Processing cancelled by user';
    });
  }

  Future<void> _uploadAndProcess() async {
    if (_selectedFile == null) return;

    // Reset cancel flag
    setState(() {
      _isCancelled = false;
    });

    // Upload
    setState(() {
      _isUploading = true;
      _uploadProgress = 0.0;
      _errorMessage = null;
    });

    try {
      final uploadResult = await _uploadService.uploadVideo(_selectedFile!);
      
      // Check if cancelled during upload
      if (_isCancelled) {
        setState(() {
          _isUploading = false;
        });
        return;
      }
      
      if (uploadResult['success'] == true) {
        setState(() {
          _videoId = uploadResult['video_id'];
          _isUploading = false;
          _isProcessing = true;
        });

        // Process
        final processResult = await _uploadService.processVideo(_videoId!);
        
        // Check if cancelled during processing
        if (_isCancelled) {
          setState(() {
            _isProcessing = false;
          });
          return;
        }
        
        setState(() {
          _isProcessing = false;
          if (processResult['success'] == true) {
            _processResult = processResult;
            // Notify parent to refresh video list
            widget.onVideoProcessed?.call();
          } else {
            _errorMessage = processResult['message'] ?? 'Processing failed';
          }
        });
      } else {
        setState(() {
          _isUploading = false;
          _errorMessage = uploadResult['message'] ?? 'Upload failed';
        });
      }
    } catch (e) {
      if (!_isCancelled) {
        setState(() {
          _isUploading = false;
          _isProcessing = false;
          _errorMessage = 'Error: $e';
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: Row(
        children: [
          const Icon(LucideIcons.upload, size: 24),
          const SizedBox(width: 8),
          const Text('Upload Video'),
        ],
      ),
      content: SizedBox(
        width: 500,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              // File picker
              if (_selectedFile == null)
                OutlinedButton.icon(
                  onPressed: _isUploading || _isProcessing ? null : _pickVideo,
                  icon: const Icon(LucideIcons.fileVideo),
                  label: const Text('Choose Video File'),
                  style: OutlinedButton.styleFrom(
                    padding: const EdgeInsets.all(24),
                  ),
                )
              else
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            const Icon(LucideIcons.fileVideo, color: Colors.purple),
                            const SizedBox(width: 8),
                            Expanded(
                              child: Text(
                                _selectedFile!.path.split(Platform.pathSeparator).last,
                                style: const TextStyle(fontWeight: FontWeight.bold),
                                overflow: TextOverflow.ellipsis,
                              ),
                            ),
                            if (!_isUploading && !_isProcessing)
                              IconButton(
                                icon: const Icon(Icons.close, size: 20),
                                onPressed: () {
                                  setState(() {
                                    _selectedFile = null;
                                    _videoId = null;
                                    _processResult = null;
                                  });
                                },
                              ),
                          ],
                        ),
                        const SizedBox(height: 8),
                        Text(
                          'Size: ${(_selectedFile!.lengthSync() / 1024 / 1024).toStringAsFixed(2)} MB',
                          style: TextStyle(color: Colors.grey[600], fontSize: 12),
                        ),
                      ],
                    ),
                  ),
                ),

              const SizedBox(height: 16),

              // Upload progress
              if (_isUploading)
                Column(
                  children: [
                    const LinearProgressIndicator(),
                    const SizedBox(height: 8),
                    Text('Uploading video...', style: TextStyle(color: Colors.grey[600])),
                  ],
                ),

              // Processing progress
              if (_isProcessing)
                Column(
                  children: [
                    const CircularProgressIndicator(),
                    const SizedBox(height: 16),
                    const Text('Processing video with AI...'),
                    const SizedBox(height: 8),
                    Text(
                      'This may take a few minutes',
                      style: TextStyle(color: Colors.grey[600], fontSize: 12),
                    ),
                  ],
                ),

              // Results
              if (_processResult != null) ...[
                Card(
                  color: Colors.green[50],
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Icon(Icons.check_circle, color: Colors.green[700]),
                            const SizedBox(width: 8),
                            const Text(
                              'Processing Complete!',
                              style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                            ),
                          ],
                        ),
                        const SizedBox(height: 16),
                        _buildResultRow('Total Frames', '${_processResult!['total_frames']}'),
                        _buildResultRow('Violations Found', '${_processResult!['violations_count']}'),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                
                // Tabbed interface for Video and Frames
                DefaultTabController(
                  length: 2,
                  child: Column(
                    children: [
                      TabBar(
                        labelColor: Colors.purple,
                        unselectedLabelColor: Colors.grey,
                        indicatorColor: Colors.purple,
                        tabs: const [
                          Tab(
                            icon: Icon(LucideIcons.video),
                            text: 'Processed Video',
                          ),
                          Tab(
                            icon: Icon(LucideIcons.film),
                            text: 'Frames Gallery',
                          ),
                        ],
                      ),
                      SizedBox(
                        height: 500,
                        child: TabBarView(
                          children: [
                            // Tab 1: Video Player
                            Padding(
                              padding: const EdgeInsets.all(16),
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  const Text(
                                    'Processed Video:',
                                    style: TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
                                  ),
                                  const SizedBox(height: 8),
                                  VideoPlayerWidget(
                                    videoUrl: _uploadService.getProcessedVideoUrl(_videoId!),
                                  ),
                                  const SizedBox(height: 16),
                                  ElevatedButton.icon(
                                    onPressed: () {
                                      final url = _uploadService.getProcessedVideoUrl(_videoId!);
                                      ScaffoldMessenger.of(context).showSnackBar(
                                        SnackBar(content: Text('Download: $url')),
                                      );
                                    },
                                    icon: const Icon(LucideIcons.download),
                                    label: const Text('Download Video'),
                                    style: ElevatedButton.styleFrom(
                                      backgroundColor: Colors.green,
                                      foregroundColor: Colors.white,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                            
                            // Tab 2: Frames Gallery
                            FrameGalleryViewer(
                              videoId: _videoId!,
                              baseUrl: _uploadService.baseUrl,
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ],

              // Error
              if (_errorMessage != null)
                Card(
                  color: Colors.red[50],
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Row(
                      children: [
                        Icon(Icons.error_outline, color: Colors.red[700]),
                        const SizedBox(width: 8),
                        Expanded(
                          child: Text(
                            _errorMessage!,
                            style: TextStyle(color: Colors.red[700]),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
            ],
          ),
        ),
      ),
      actions: [
        // Cancel button (shown when uploading or processing)
        if (_isUploading || _isProcessing)
          TextButton.icon(
            onPressed: _cancelProcessing,
            icon: const Icon(Icons.cancel_outlined),
            label: const Text('Cancel'),
            style: TextButton.styleFrom(
              foregroundColor: Colors.red,
            ),
          ),
        
        // Close button (disabled when processing)
        TextButton(
          onPressed: _isUploading || _isProcessing ? null : () => Navigator.pop(context),
          child: const Text('Close'),
        ),
        
        // Process button
        if (_selectedFile != null && _processResult == null && !_isUploading && !_isProcessing)
          FilledButton.icon(
            onPressed: _uploadAndProcess,
            icon: const Icon(LucideIcons.play),
            label: const Text('Process Video'),
            style: FilledButton.styleFrom(
              backgroundColor: Colors.purple,
            ),
          ),
      ],
    );
  }

  Widget _buildResultRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: TextStyle(color: Colors.grey[700])),
          Text(
            value,
            style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
          ),
        ],
      ),
    );
  }
}
