import 'dart:async';
import 'dart:convert';
import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:camera/camera.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/services/auth_service.dart';
import '../../../core/services/camera_service.dart';

class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final _formKey = GlobalKey<FormState>();
  final _nameController = TextEditingController();
<<<<<<< HEAD
=======
  final _emailController = TextEditingController();
>>>>>>> origin/dashboard-final-integration
  final _passwordController = TextEditingController();
  
  final _cameraService = CameraService();
  bool _isCameraInitialized = false;
  bool _isRegistering = false;
  bool _showCamera = false; // New state for 2-step flow
  DateTime _lastFrameTime = DateTime.fromMillisecondsSinceEpoch(0);

  final _cameraKey = GlobalKey(); // Key for RepaintBoundary

  @override
  void initState() {
    super.initState();
  }

  Future<void> _initializeCamera() async {
    try {
      await _cameraService.startRemoteStream('register');
      if (mounted) {
        setState(() => _isCameraInitialized = true);
        _startAutoScan();
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Camera connection error: $e')),
        );
        setState(() => _showCamera = false);
      }
    }
  }

  void _startAutoScan() {
    _cameraService.frameStream.listen((bytes) async {
      if (!mounted || !_showCamera || _isRegistering) return;
      
      // Throttle: Process 1 frame every 2 seconds (registration needs clearer face)
      if (DateTime.now().difference(_lastFrameTime).inMilliseconds < 2000) return;
      _lastFrameTime = DateTime.now();

      setState(() => _isRegistering = true);
      
      try {
        final imageData = base64Encode(bytes);
        final authService = AuthService();
        
        final result = await authService.register(
          _nameController.text, 
          _passwordController.text,
<<<<<<< HEAD
=======
          email: _emailController.text,
>>>>>>> origin/dashboard-final-integration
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
            Navigator.pop(context);
          } else {
             if (result['message'].contains("User already exists")) {
                await _cameraService.stopRemoteStream();
                ScaffoldMessenger.of(context).showSnackBar(
                  SnackBar(content: Text(result['message']), backgroundColor: Colors.red),
                );
                setState(() => _showCamera = false);
             }
             print("Registration scan failed: ${result['message']}");
          }
        }
      } catch (e) {
        print("Error processing frame: $e");
      } finally {
        if (mounted) setState(() => _isRegistering = false);
      }
    });
  }

  @override
  void dispose() {
    _cameraService.stopRemoteStream();
    _nameController.dispose();
<<<<<<< HEAD
=======
    _emailController.dispose();
>>>>>>> origin/dashboard-final-integration
    _passwordController.dispose();
    super.dispose();
  }

  void _handleCreateAccount() {
    if (_formKey.currentState!.validate()) {
      setState(() => _showCamera = true);
      _initializeCamera();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Create Account'),
        backgroundColor: Colors.transparent,
        elevation: 0,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back, color: Colors.black),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: Row(
        children: [
          // Left: Form or Instructions
          Expanded(
            flex: 1,
            child: Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 400),
                child: Padding(
                  padding: const EdgeInsets.all(32.0),
                  child: _showCamera 
                    ? Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Text(
                            'Scanning Face...',
                            style: Theme.of(context).textTheme.headlineMedium,
                          ),
                          const SizedBox(height: 16),
                          const Text(
                            "Please look at the camera to complete registration.",
                            textAlign: TextAlign.center,
                            style: TextStyle(color: Colors.grey),
                          ),
                          const SizedBox(height: 32),
                          // Add a button to manually trigger "Capture" if needed, 
                          // or we can rely on auto-capture from backend later.
                          // For now, let's keep it simple: Stream is visible.
                          const SizedBox(height: 32),
                          TextButton(
                            onPressed: () {
                              _cameraService.stopRemoteStream();
                              setState(() => _showCamera = false);
                            },
                            child: const Text("Cancel"),
                          )
                        ],
                      )
                    : Form(
                        key: _formKey,
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Text(
                              'Register New User',
                              style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                                    fontWeight: FontWeight.bold,
                                  ),
                            ),
                            const SizedBox(height: 32),
                            TextFormField(
                              controller: _nameController,
                              decoration: const InputDecoration(
                                labelText: 'Full Name',
                                prefixIcon: Icon(Icons.person),
                                border: OutlineInputBorder(),
                              ),
<<<<<<< HEAD
                              validator: (value) => value?.isEmpty ?? true ? 'Required' : null,
=======
                              validator: (value) {
                                if (value == null || value.isEmpty) return 'Required';
                                if (value.length < 3) return 'Name must be at least 3 characters';
                                return null;
                              },
                            ),
                            const SizedBox(height: 16),
                            TextFormField(
                              controller: _emailController,
                              keyboardType: TextInputType.emailAddress,
                              decoration: const InputDecoration(
                                labelText: 'Email Address',
                                prefixIcon: Icon(Icons.email),
                                border: OutlineInputBorder(),
                              ),
                              validator: (value) {
                                if (value == null || value.isEmpty) return 'Required';
                                final emailRegex = RegExp(r"^[a-zA-Z0-9.a-zA-Z0-9.!#$%&'*+-/=?^_`{|}~]+@[a-zA-Z0-9]+\.[a-zA-Z]+");
                                if (!emailRegex.hasMatch(value)) {
                                  return 'Enter a valid email (e.g., user@example.com)';
                                }
                                return null;
                              },
>>>>>>> origin/dashboard-final-integration
                            ),
                            const SizedBox(height: 16),
                            TextFormField(
                              controller: _passwordController,
                              obscureText: true,
                              decoration: const InputDecoration(
                                labelText: 'Password',
                                prefixIcon: Icon(Icons.lock),
                                border: OutlineInputBorder(),
                              ),
<<<<<<< HEAD
                              validator: (value) => value?.isEmpty ?? true ? 'Required' : null,
=======
                              validator: (value) {
                                if (value == null || value.isEmpty) return 'Required';
                                if (value.length < 8) return 'Must be at least 8 characters';
                                if (!value.contains(RegExp(r'[A-Z]'))) return 'Must contain at least one uppercase letter';
                                if (!value.contains(RegExp(r'[a-z]'))) return 'Must contain at least one lowercase letter';
                                if (!value.contains(RegExp(r'[0-9]'))) return 'Must contain at least one number';
                                if (!value.contains(RegExp(r'[!@#$%^&*(),.?":{}|<>]'))) return 'Must contain at least one special character';
                                return null;
                              },
>>>>>>> origin/dashboard-final-integration
                            ),
                            const SizedBox(height: 32),
                            FilledButton(
                              onPressed: _handleCreateAccount,
                              style: FilledButton.styleFrom(
                                padding: const EdgeInsets.all(20),
                              ),
                              child: const Text('Create Account & Scan Face'),
                            ),
                          ],
                        ),
                      ),
                ),
              ),
            ),
          ),
          // Right: Camera (Only visible when _showCamera is true)
          if (_showCamera)
            Expanded(
              flex: 1,
              child: Container(
                color: Colors.black,
                child: _isCameraInitialized
                    ? StreamBuilder<Uint8List>(
                        stream: _cameraService.frameStream,
                        builder: (context, snapshot) {
                          if (snapshot.hasData) {
                            return Image.memory(
                              snapshot.data!,
                              fit: BoxFit.cover,
                              gaplessPlayback: true,
                            );
                          } else {
                            return const Center(child: CircularProgressIndicator(color: Colors.white));
                          }
                        },
                      )
                    : const Center(child: CircularProgressIndicator(color: Colors.white)),
              ),
            ),
        ],
      ),
    );
  }
}
