import 'dart:convert';
import 'package:http/http.dart' as http;

class ViolationsService {
  static const String _baseUrl = 'http://127.0.0.1:5000';

  /// Get recent violations
  Future<Map<String, dynamic>> getRecentViolations({
    int limit = 100,
    String? cameraId,
  }) async {
    try {
      final queryParams = {
        'limit': limit.toString(),
        if (cameraId != null) 'camera_id': cameraId,
      };

      final uri = Uri.parse('$_baseUrl/api/violations/recent')
          .replace(queryParameters: queryParams);

      final response = await http.get(uri);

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

  /// Get violation statistics
  Future<Map<String, dynamic>> getViolationStats({
    int hours = 24,
    String? topic,
    String? people,
  }) async {
    try {
      final queryParams = {
        'hours': hours.toString(),
        if (topic != null) 'topic': topic,
        if (people != null) 'people': people,
      };

      final uri = Uri.parse('$_baseUrl/api/violations/stats')
          .replace(queryParameters: queryParams);

      final response = await http.get(uri);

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

  /// Get attendance statistics
  Future<List<Map<String, dynamic>>> getAttendanceStats({int hours = 24}) async {
    try {
      final uri = Uri.parse('$_baseUrl/api/stats/attendance')
          .replace(queryParameters: {'hours': hours.toString()});

      final response = await http.get(uri);

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data['success'] == true && data['stats'] != null) {
          return List<Map<String, dynamic>>.from(data['stats']);
        }
      }
      return [];
    } catch (e) {
      print('Error fetching attendance: $e');
      return [];
    }
  }

  /// Get violations filtered by type
  Future<Map<String, dynamic>> getViolationsByType({
    int hours = 24,
    String? violationType,
  }) async {
    try {
      final queryParams = {
        'hours': hours.toString(),
        if (violationType != null) 'type': violationType,
      };

      final uri = Uri.parse('$_baseUrl/api/violations/recent')
          .replace(queryParameters: queryParams);

      final response = await http.get(uri);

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

  /// Get detailed violation statistics grouped by type
  Future<Map<String, dynamic>> getDetailedViolationStats({
    int hours = 24,
  }) async {
    try {
      final uri = Uri.parse('$_baseUrl/api/violations/stats')
          .replace(queryParameters: {'hours': hours.toString()});

      final response = await http.get(uri);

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
}
