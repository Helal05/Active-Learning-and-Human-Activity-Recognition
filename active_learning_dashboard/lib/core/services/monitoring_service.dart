import 'dart:convert';
import 'package:http/http.dart' as http;

class MonitoringService {
  static const String _baseUrl = 'http://127.0.0.1:5000';

  /// Get list of all cameras
  Future<Map<String, dynamic>> getCameras() async {
    try {
      final response = await http.get(
        Uri.parse('$_baseUrl/api/cameras/list'),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'success': false,
          'message': 'Server error: ${response.statusCode}'
        };
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }

  /// Add a new camera
  Future<Map<String, dynamic>> addCamera({
    required String cameraId,
    required String name,
    required String source,
    int fps = 25,
  }) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/api/cameras/add'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'camera_id': cameraId,
          'name': name,
          'source': source,
          'fps': fps,
        }),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'success': false,
          'message': 'Server error: ${response.statusCode}'
        };
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }

  /// Start a camera
  Future<Map<String, dynamic>> startCamera(String cameraId) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/api/cameras/$cameraId/start'),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'success': false,
          'message': 'Server error: ${response.statusCode}'
        };
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }

  /// Stop a camera
  Future<Map<String, dynamic>> stopCamera(String cameraId) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/api/cameras/$cameraId/stop'),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'success': false,
          'message': 'Server error: ${response.statusCode}'
        };
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }

  /// Get camera status
  Future<Map<String, dynamic>> getCameraStatus(String cameraId) async {
    try {
      final response = await http.get(
        Uri.parse('$_baseUrl/api/cameras/$cameraId/status'),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'success': false,
          'message': 'Server error: ${response.statusCode}'
        };
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }

  /// Get camera feed URL
  String getCameraFeedUrl(String cameraId) {
    return '$_baseUrl/api/cameras/$cameraId/feed';
  }
}
