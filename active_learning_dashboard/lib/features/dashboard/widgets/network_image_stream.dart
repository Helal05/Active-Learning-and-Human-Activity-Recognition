import 'dart:async';
import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:lucide_icons/lucide_icons.dart';

class NetworkImageStream extends StatefulWidget {
  final String imageUrl;
  final BoxFit fit;

  const NetworkImageStream({
    super.key,
    required this.imageUrl,
    this.fit = BoxFit.cover,
  });

  @override
  State<NetworkImageStream> createState() => _NetworkImageStreamState();
}

class _NetworkImageStreamState extends State<NetworkImageStream> {
  // ignore: cancel_subscriptions
  StreamSubscription? _subscription;
  http.Client? _client;
  Uint8List? _imageBytes;
  bool _hasError = false;
  String? _errorMessage;
  int _reconnectAttempts = 0;

  @override
  void initState() {
    super.initState();
    _startStream();
  }

  @override
  void didUpdateWidget(NetworkImageStream oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (widget.imageUrl != oldWidget.imageUrl) {
      _stopStream();
      _startStream();
    }
  }

  @override
  void dispose() {
    _stopStream();
    super.dispose();
  }

  void _stopStream() {
    _subscription?.cancel();
    _subscription = null;
    _client?.close();
    _client = null;
  }

  Future<void> _startStream() async {
    _stopStream();
    if (!mounted) return;

    setState(() {
      _hasError = false;
      _errorMessage = null;
    });

    try {
      _client = http.Client();
      final request = http.Request('GET', Uri.parse(widget.imageUrl));
      final response = await _client!.send(request);

      if (response.statusCode != 200) {
        throw Exception('Server returned ${response.statusCode}');
      }

      final streamToCheck = response.stream;
      List<int> buffer = [];
      
      _subscription = streamToCheck.listen(
        (List<int> chunk) {
          buffer.addAll(chunk);
          
          // Process buffer for MJPEG frames
          // Look for JPEG delimiters: SOI (FF D8) and EOI (FF D9)
          
          int start = -1;
          
          while (true) {
            // Find SOI
            if (start == -1) {
              for (int i = 0; i < buffer.length - 1; i++) {
                if (buffer[i] == 0xFF && buffer[i+1] == 0xD8) {
                  start = i;
                  break;
                }
              }
            }

            if (start == -1) {
              // No start found, keep last byte just inside case it's FF
              if (buffer.isNotEmpty) {
                final last = buffer.last;
                buffer.clear();
                buffer.add(last);
              }
              break; 
            }
            
            // Find EOI
            int end = -1;
            for (int i = start + 2; i < buffer.length - 1; i++) {
              if (buffer[i] == 0xFF && buffer[i+1] == 0xD9) {
                end = i + 2;
                break;
              }
            }
            
            if (end != -1) {
               // Found a complete frame
               final imageBytes = Uint8List.fromList(buffer.sublist(start, end));
               
               if (mounted) {
                 // Use addPostFrameCallback to avoid build collisions and throttle slightly
                 // but for lowest latency direct setState is usually preferred.
                 // We rely on Flutter's own efficient repainting.
                 setState(() {
                   _imageBytes = imageBytes;
                   _hasError = false;
                   _reconnectAttempts = 0;
                 });
               }
               
               // Remove processed frame from buffer and continue searching
               buffer.removeRange(0, end);
               start = -1; // Reset start to search again in remaining buffer
            } else {
              // No end found yet, wait for more data
              break;
            }
          }

          // Safety: Prevent buffer overflow if stream is corrupted
          if (buffer.length > 5 * 1024 * 1024) {
            buffer.clear(); 
          }
        },
        onError: (e) {
          print('Stream error: $e');
          _handleError(e.toString());
        },
        onDone: () {
          _handleError('Stream connection closed');
        },
      );
    } catch (e) {
      _handleError(e.toString());
    }
  }

  void _handleError(String error) {
    if (!mounted) return;
    
    setState(() {
      _hasError = true;
      _errorMessage = error;
    });
    
    // Try to reconnect with exponential backoff
    if (_reconnectAttempts < 5) {
      _reconnectAttempts++;
      final delay = Duration(seconds: _reconnectAttempts);
      Future.delayed(delay, () {
        if (mounted) _startStream();
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      color: Colors.black87,
      child: Center(
        child: _buildContent(),
      ),
    );
  }

  Widget _buildContent() {
    if (_hasError) {
      return Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          const Icon(LucideIcons.videoOff, size: 48, color: Colors.white54),
          const SizedBox(height: 8),
          const Text(
            'Reconnecting...',
             style: TextStyle(color: Colors.white54),
          ),
          if (_errorMessage != null)
            Padding(
              padding: const EdgeInsets.all(8.0),
              child: Text(
                _errorMessage!,
                style: const TextStyle(color: Colors.white24, fontSize: 10),
                textAlign: TextAlign.center,
              ),
            ),
        ],
      );
    }

    if (_imageBytes != null) {
      return Image.memory(
        _imageBytes!,
        gaplessPlayback: true,
        fit: widget.fit,
      );
    }

    return const CircularProgressIndicator();
  }
}
