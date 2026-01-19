import 'dart:convert';
import 'package:http/http.dart' as http;

class ActiveLearningService {
  static const String _baseUrl = 'http://127.0.0.1:5000';

  /// Get uncertain samples for review
  Future<Map<String, dynamic>> getUncertainSamples({int limit = 50}) async {
    try {
      final uri = Uri.parse('$_baseUrl/api/active_learning/queue')
          .replace(queryParameters: {'limit': limit.toString()});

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

  /// Submit feedback for a sample
  Future<Map<String, dynamic>> submitFeedback({
    required int sampleId,
    required String feedback, // 'correct' or 'incorrect'
    String reviewedBy = 'user',
  }) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/api/active_learning/feedback'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'sample_id': sampleId,
          'feedback': feedback,
          'reviewed_by': reviewedBy,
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

  /// Get active learning statistics
  Future<Map<String, dynamic>> getStats() async {
    try {
      final response = await http.get(
        Uri.parse('$_baseUrl/api/active_learning/stats'),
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
}
