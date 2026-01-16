import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;
import 'package:file_picker/file_picker.dart';

class VideoUploadService {
  static const String _baseUrl = 'http://127.0.0.1:5000';
  
  String get baseUrl => _baseUrl;

  /// Upload a video file
  Future<Map<String, dynamic>> uploadVideo(File videoFile) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$_baseUrl/api/videos/upload'),
      );

      request.files.add(
        await http.MultipartFile.fromPath('video', videoFile.path),
      );

      var streamedResponse = await request.send();
      var response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'success': false,
          'message': 'Upload failed: ${response.statusCode}'
        };
      }
    } catch (e) {
      return {'success': false, 'message': 'Upload error: $e'};
    }
  }

  /// Process an uploaded video
  Future<Map<String, dynamic>> processVideo(String videoId) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/api/videos/$videoId/process'),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'success': false,
          'message': 'Processing failed: ${response.statusCode}'
        };
      }
    } catch (e) {
      return {'success': false, 'message': 'Processing error: $e'};
    }
  }

  /// Get violations for a video
  Future<Map<String, dynamic>> getVideoViolations(String videoId) async {
    try {
      final response = await http.get(
        Uri.parse('$_baseUrl/api/videos/$videoId/violations'),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'success': false,
          'message': 'Failed to get violations'
        };
      }
    } catch (e) {
      return {'success': false, 'message': 'Error: $e'};
    }
  }

  /// Get download URL for processed video
  String getProcessedVideoUrl(String videoId) {
    return '$_baseUrl/api/videos/$videoId/download';
  }

  /// List all uploaded videos
  Future<Map<String, dynamic>> listVideos() async {
    try {
      final response = await http.get(
        Uri.parse('$_baseUrl/api/videos/list'),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'success': false,
          'message': 'Failed to list videos'
        };
      }
    } catch (e) {
      return {'success': false, 'message': 'Error: $e'};
    }
  }

  /// Delete a video
  Future<Map<String, dynamic>> deleteVideo(String videoId) async {
    try {
      final response = await http.delete(
        Uri.parse('$_baseUrl/api/videos/$videoId'),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'success': false,
          'message': 'Failed to delete video'
        };
      }
    } catch (e) {
      return {'success': false, 'message': 'Errors: $e'};
    }
  }
}
