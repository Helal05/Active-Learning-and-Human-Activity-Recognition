import 'dart:async';
import 'dart:convert';
import 'dart:typed_data';
import 'package:http/http.dart' as http;

class CameraService {
  final String _baseUrl = 'http://127.0.0.1:5000';
  bool _isStreaming = false;
  
  // Stream controller to broadcast frames to UI
  final StreamController<Uint8List> _frameController = StreamController<Uint8List>.broadcast();
  Stream<Uint8List> get frameStream => _frameController.stream;

  Future<void> initialize() async {
    // No-op
  }

  Future<void> startRemoteStream(String mode, {String? username}) async {
    print("DEBUG: startRemoteStream called with mode=$mode");
    try {
      // 1. Tell server to open camera
      print("DEBUG: Sending POST to $_baseUrl/start_camera");
      final response = await http.post(
        Uri.parse('$_baseUrl/start_camera'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'mode': mode,
          'username': username,
        }),
      );
      
      print("DEBUG: start_camera response: ${response.statusCode}");
      if (response.statusCode == 200) {
        _isStreaming = true;
        _startPollingLoop();
      } else {
        print("DEBUG: Failed to start camera. Body: ${response.body}");
        throw Exception('Failed to start remote camera');
      }
    } catch (e) {
      print("Error starting remote camera: $e");
      throw e;
    }
  }

  void _startPollingLoop() async {
    print("DEBUG: Starting polling loop");
    while (_isStreaming) {
      try {
        final response = await http.get(Uri.parse('$_baseUrl/snapshot'));
        // print("DEBUG: Snapshot response: ${response.statusCode}"); // Commented out to avoid spam
        if (response.statusCode == 200) {
          _frameController.add(response.bodyBytes);
        } else {
           print("DEBUG: Snapshot failed: ${response.statusCode}");
        }
      } catch (e) {
        print("Error polling snapshot: $e");
      }
      // Throttle to ~20 FPS (50ms)
      await Future.delayed(const Duration(milliseconds: 50));
    }
    print("DEBUG: Polling loop stopped");
  }

  Future<void> stopRemoteStream() async {
    _isStreaming = false;
    try {
      await http.post(Uri.parse('$_baseUrl/stop_camera'));
    } catch (e) {
      print("Error stopping remote camera: $e");
    }
  }
  
  // Legacy stubs
  dynamic get controller => null;
  Future<void> dispose() async => await stopRemoteStream();
  Future<void> startStreamFromUi(dynamic key, Function(dynamic) onFrame) async {}
  Future<void> stopStream() async => await stopRemoteStream();
}
