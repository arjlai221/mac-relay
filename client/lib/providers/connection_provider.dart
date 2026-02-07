import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../services/api_service.dart';
import '../services/websocket_service.dart';

class ConnectionProvider extends ChangeNotifier {
  String? _serverUrl;
  String? _token;
  ApiService? _apiService;
  WebSocketService? _wsService;
  bool _isConnected = false;

  String? get serverUrl => _serverUrl;
  String? get token => _token;
  ApiService? get api => _apiService;
  bool get isConnected => _isConnected;
  bool get isConfigured => _serverUrl != null && _token != null;

  Future<void> loadSaved() async {
    final prefs = await SharedPreferences.getInstance();
    _serverUrl = prefs.getString('server_url');
    _token = prefs.getString('auth_token');
    if (isConfigured) {
      _initServices();
    }
    notifyListeners();
  }

  Future<bool> configure(String url, String token) async {
    _serverUrl = url.endsWith('/') ? url.substring(0, url.length - 1) : url;
    _token = token;

    _initServices();

    final healthy = await _apiService!.healthCheck();
    if (!healthy) {
      _apiService = null;
      _serverUrl = null;
      _token = null;
      return false;
    }

    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('server_url', _serverUrl!);
    await prefs.setString('auth_token', _token!);

    _connectWebSocket();
    notifyListeners();
    return true;
  }

  void _initServices() {
    _apiService = ApiService(baseUrl: _serverUrl!, token: _token!);
  }

  void _connectWebSocket() {
    _wsService?.disconnect();
    final wsUrl = _serverUrl!.replaceFirst('http', 'ws');
    _wsService = WebSocketService(
      url: wsUrl,
      token: _token!,
      onMessage: _handleWsMessage,
      onConnected: () {
        _isConnected = true;
        notifyListeners();
      },
      onDisconnected: () {
        _isConnected = false;
        notifyListeners();
      },
    );
    _wsService!.connect();
  }

  void _handleWsMessage(Map<String, dynamic> data) {
    // Will be handled by ChatProvider listening to this
  }

  WebSocketService? get ws => _wsService;

  Future<void> disconnect() async {
    _wsService?.disconnect();
    _apiService = null;
    _serverUrl = null;
    _token = null;
    _isConnected = false;
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('server_url');
    await prefs.remove('auth_token');
    notifyListeners();
  }
}
