import 'dart:async';
import 'dart:convert';
import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:camera/camera.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/services/auth_service.dart';
import '../../../core/services/camera_service.dart';
import '../../dashboard/screens/dashboard_layout.dart';
import 'register_screen.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _usernameController = TextEditingController();
  final _passwordController = TextEditingController();
  
  final _cameraService = CameraService();
  bool _isVerifying = false;
  bool _isFaceLoginActive = false;
  DateTime _lastFrameTime = DateTime.fromMillisecondsSinceEpoch(0);

  final _cameraKey = GlobalKey(); // Key for RepaintBoundary

  @override
  void initState() {
    super.initState();
  }

  Future<void> _initializeCamera() async {
    try {
      await _cameraService.startRemoteStream('login', username: _usernameController.text);
      if (mounted) {
        setState(() => _isFaceLoginActive = true);
        _startAutoScan();
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Camera connection error: $e')),
        );
        setState(() => _isFaceLoginActive = false);
      }
    }
  }

  void _startAutoScan() {
    // Listen to the stream and process frames periodically
    _cameraService.frameStream.listen((bytes) async {
      if (!mounted || !_isFaceLoginActive || _isVerifying) return;
      if (_usernameController.text.isEmpty) return;

      // Throttle: Process 1 frame every 1.5 seconds
      if (DateTime.now().difference(_lastFrameTime).inMilliseconds < 1500) return;
      
      _lastFrameTime = DateTime.now();

      setState(() => _isVerifying = true);

      try {
        final imageData = base64Encode(bytes);
        final authService = AuthService();
        
        // print("DEBUG: Sending frame for login..."); // Optional debug
        final result = await authService.login(
          _usernameController.text, 
          // No password needed for Face ID now
          imageData: imageData,
          width: 0, 
          height: 0
        );

        if (mounted) {
          if (result['success']) {
            await _cameraService.stopRemoteStream();
            ScaffoldMessenger.of(context).showSnackBar(
              SnackBar(content: Text(result['message']), backgroundColor: Colors.green),
            );
            Navigator.pushReplacement(
              context,
              MaterialPageRoute(builder: (context) => DashboardLayout(onThemeToggle: () {})),
            );
            // Show feedback for failure
<<<<<<< HEAD
            if (result['message'] == "User not found." || 
                result['message'] == "Incorrect password." || 
                result['message'] == "Corrupted registered face." ||
                result['message'] == "User face data not found.") {
=======
            if (result['message'] == "User not found" || 
                result['message'] == "Incorrect password" || 
                result['message'] == "Corrupted saved face data" ||
                result['message'] == "No registered face data") {
>>>>>>> origin/dashboard-final-integration
              
              // Critical errors: Stop scanning and show error
              await _cameraService.stopRemoteStream();
              setState(() => _isFaceLoginActive = false);
              
              ScaffoldMessenger.of(context).showSnackBar(
                SnackBar(
                  content: Text(result['message']), 
                  backgroundColor: Colors.red,
                  duration: const Duration(seconds: 3),
                ),
              );
            } else {
              // Transient errors (e.g. "Face not recognized"): Just print or show subtle feedback
              // We don't want to stop scanning here, just let the user keep trying
               print("Login failed: ${result['message']}");
            }
          }
        }
      } catch (e) {
        print("Error processing frame: $e");
      } finally {
        if (mounted) setState(() => _isVerifying = false);
      }
    });
  }

  @override
  void dispose() {
    _cameraService.stopRemoteStream();
    _usernameController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  void _toggleFaceLogin() {
    if (!_isFaceLoginActive) {
      if (_usernameController.text.isEmpty) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Please enter username first'), backgroundColor: Colors.orange),
        );
        return;
      }
      _initializeCamera();
    } else {
      setState(() => _isFaceLoginActive = false);
      _cameraService.stopRemoteStream();
    }
  }

  void _handleLogin() async {
    if (_formKey.currentState!.validate()) {
      setState(() => _isVerifying = true);
      final authService = AuthService();
      final result = await authService.login(_usernameController.text, password: _passwordController.text);
      setState(() => _isVerifying = false);
      
      if (mounted) {
        if (result['success']) {
          Navigator.pushReplacement(
            context,
            MaterialPageRoute(builder: (context) => DashboardLayout(onThemeToggle: () {})),
          );
        } else {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text(result['message']), backgroundColor: Colors.red),
          );
        }
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Row(
        children: [
          // Left Side - Hero Image/Branding
          Expanded(
            flex: 1,
            child: Container(
              color: AppTheme.primaryColor,
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Icon(
                    Icons.face,
                    size: 100,
                    color: Colors.white,
                  ),
                  const SizedBox(height: 24),
                  Text(
                    'Active Learning\nDashboard',
                    textAlign: TextAlign.center,
                    style: Theme.of(context).textTheme.displaySmall?.copyWith(
                          color: Colors.white,
                          fontWeight: FontWeight.bold,
                        ),
                  ),
                  const SizedBox(height: 16),
                  Text(
                    'Secure & Intelligent Monitoring',
                    style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                          color: Colors.white70,
                          ),
                  ),
                ],
              ),
            ),
          ),
          // Right Side - Login Form
          Expanded(
            flex: 1,
            child: Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 400),
                child: Padding(
                  padding: const EdgeInsets.all(32.0),
                  child: Form(
                    key: _formKey,
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Text(
                          'Welcome Back',
                          style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                                fontWeight: FontWeight.bold,
                              ),
                        ),
                        const SizedBox(height: 32),
                        TextFormField(
                          controller: _usernameController,
                          decoration: const InputDecoration(
                            labelText: 'Username',
                            prefixIcon: Icon(Icons.person),
                            border: OutlineInputBorder(),
                          ),
                          validator: (value) => value?.isEmpty ?? true ? 'Required' : null,
                        ),
                        const SizedBox(height: 16),
                        if (!_isFaceLoginActive) ...[
                          TextFormField(
                            controller: _passwordController,
                            obscureText: true,
                            decoration: const InputDecoration(
                              labelText: 'Password',
                              prefixIcon: Icon(Icons.lock),
                              border: OutlineInputBorder(),
                            ),
                            validator: (value) => value?.isEmpty ?? true ? 'Required' : null,
                          ),
                          const SizedBox(height: 24),
                          FilledButton(
                            onPressed: _isVerifying ? null : _handleLogin,
                            style: FilledButton.styleFrom(padding: const EdgeInsets.all(20)),
                            child: _isVerifying
                                ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(color: Colors.white))
                                : const Text('Sign In'),
                          ),
                        ] else ...[
                          const SizedBox(height: 24),
                          // Network Stream View
                          SizedBox(
                            height: 300,
                            child: ClipRRect(
                              borderRadius: BorderRadius.circular(12),
                              child: Stack(
                                children: [
                                  // The Stream
                                  StreamBuilder<Uint8List>(
                                    stream: _cameraService.frameStream,
                                    builder: (context, snapshot) {
                                      if (snapshot.hasData) {
                                        return Stack(
                                          children: [
                                            Image.memory(
                                              snapshot.data!,
                                              fit: BoxFit.cover,
                                              width: double.infinity,
                                              height: double.infinity,
                                              gaplessPlayback: true,
                                            ),
                                            Positioned(
                                              top: 8,
                                              left: 8,
                                              child: Text(
                                                "Frame: ${snapshot.data!.length} bytes", 
                                                style: const TextStyle(color: Colors.green, backgroundColor: Colors.black54),
                                              ),
                                            ),
                                          ],
                                        );
                                      } else if (snapshot.hasError) {
                                        return Center(child: Text("Error: ${snapshot.error}", style: const TextStyle(color: Colors.red)));
                                      } else {
                                        return Center(
                                          child: Column(
                                            mainAxisAlignment: MainAxisAlignment.center,
                                            children: [
                                              const CircularProgressIndicator(),
                                              const SizedBox(height: 8),
                                              Text("State: ${snapshot.connectionState}"),
                                              const Text("Waiting for frames..."),
                                            ],
                                          ),
                                        );
                                      }
                                    },
                                  ),
                                  
                                  // Overlay
                                  Positioned(
                                    bottom: 0,
                                    left: 0,
                                    right: 0,
                                    child: Container(
                                      color: Colors.black54,
                                      padding: const EdgeInsets.all(8),
                                      child: const Text(
                                        "Live Face Scan Active",
                                        textAlign: TextAlign.center,
                                        style: TextStyle(color: Colors.white),
                                      ),
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ),
                        ],
                        const SizedBox(height: 16),
                        OutlinedButton.icon(
                          onPressed: _toggleFaceLogin,
                          style: OutlinedButton.styleFrom(padding: const EdgeInsets.all(20)),
                          icon: Icon(_isFaceLoginActive ? Icons.close : Icons.face),
                          label: Text(_isFaceLoginActive ? 'Cancel Face Login' : 'Login with Face ID'),
                        ),
                        const SizedBox(height: 24),
                        Row(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            const Text("Don't have an account?"),
                            TextButton(
                              onPressed: () {
                                Navigator.push(
                                  context,
                                  MaterialPageRoute(
                                    builder: (context) => const RegisterScreen(),
                                  ),
                                );
                              },
                              child: const Text('Create account'),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
