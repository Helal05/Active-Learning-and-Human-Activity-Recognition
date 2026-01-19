import 'dart:convert';
import 'package:http/http.dart' as http;

class SystemService {
  static const String _baseUrl = 'http://127.0.0.1:5000';

  /// Get overall system status
  Future<Map<String, dynamic>> getSystemStatus() async {
    try {
      final response = await http.get(
        Uri.parse('$_baseUrl/api/status'),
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
