import 'dart:convert';
import 'package:http/http.dart' as http;

class AuthService {
  static const String _baseUrl = 'http://127.0.0.1:5000';

  Future<Map<String, dynamic>> login(String name, {String? password, String? imageData, int? width, int? height}) async {
    try {
<<<<<<< HEAD
      final response = await http.post(
        Uri.parse('$_baseUrl/login'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'name': name, 
          'password': password,
          'image_data': imageData,
          'width': width,
          'height': height
        }),
=======
      final isFaceLogin = imageData != null && imageData.isNotEmpty;
      final endpoint = isFaceLogin ? '/api/auth/face_login' : '/api/auth/login';
      
      final body = isFaceLogin 
          ? {'name': name, 'image': imageData}
          : {'name': name, 'password': password};

      final response = await http.post(
        Uri.parse('$_baseUrl$endpoint'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(body),
>>>>>>> origin/dashboard-final-integration
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
<<<<<<< HEAD
        return {
          'success': false,
          'message': 'Server error: ${response.statusCode}'
        };
=======
        // Handle 401/404 specifically if needed, but returning body is fine if it has message
        try {
          return jsonDecode(response.body);
        } catch (_) {
          return {
            'success': false,
            'message': 'Server error: ${response.statusCode}'
          };
        }
>>>>>>> origin/dashboard-final-integration
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }

<<<<<<< HEAD
  Future<Map<String, dynamic>> logout(String name, {String? imageData, int? width, int? height}) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/logout'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'name': name, 
          'image_data': imageData,
          'width': width,
          'height': height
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

  Future<Map<String, dynamic>> register(String name, String password, {String? imageData, int? width, int? height}) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/register'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'name': name, 
          'password': password,
          'image_data': imageData,
          'width': width,
          'height': height
=======
  Future<Map<String, dynamic>> logout(String name) async {
    // Logout is client-side mostly for tokens, but we can log it
    // For now we don't have a specific logout endpoint in the new auth routes
    // simpler to just return success or add a log endpoint if needed.
    return {'success': true, 'message': 'Logged out'};
  }

  Future<Map<String, dynamic>> register(String name, String password, {String? email, String? imageData, int? width, int? height}) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/api/auth/register'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'name': name,
          'email': email,
          'password': password,
          'image': imageData, // Changed from image_data to match backend
>>>>>>> origin/dashboard-final-integration
        }),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
<<<<<<< HEAD
        return {
          'success': false,
          'message': 'Server error: ${response.statusCode}'
        };
=======
        try {
          return jsonDecode(response.body);
        } catch (_) {
           return {
            'success': false,
            'message': 'Server error: ${response.statusCode}'
          };
        }
>>>>>>> origin/dashboard-final-integration
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }
}
