import 'dart:convert';
import 'package:http/http.dart' as http;

class ReportsService {
  static const String _baseUrl = 'http://127.0.0.1:5000';

  /// Generate AI safety report
  Future<Map<String, dynamic>> generateReport({int hours = 24}) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/api/reports/generate'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'hours': hours}),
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

  /// Get latest report
  Future<Map<String, dynamic>> getLatestReport() async {
    try {
      final response = await http.get(
        Uri.parse('$_baseUrl/api/reports/latest'),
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
