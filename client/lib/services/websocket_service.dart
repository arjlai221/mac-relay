import 'dart:async';
import 'dart:convert';
import 'dart:math';

import 'package:web_socket_channel/web_socket_channel.dart';

typedef MessageHandler = void Function(Map<String, dynamic> data);

class WebSocketService {
  final String url;
  final String token;
  final MessageHandler onMessage;
  final VoidCallback? onConnected;
  final VoidCallback? onDisconnected;

  WebSocketChannel? _channel;
  StreamSubscription? _subscription;
  bool _shouldReconnect = true;
  int _reconnectAttempts = 0;
  static const _maxReconnectDelay = Duration(seconds: 30);

  WebSocketService({
    required this.url,
    required this.token,
    required this.onMessage,
    this.onConnected,
    this.onDisconnected,
  });

  void connect() {
    _shouldReconnect = true;
    _doConnect();
  }

  void _doConnect() {
    final wsUrl = Uri.parse('$url/ws?token=$token');
    _channel = WebSocketChannel.connect(wsUrl);

    _subscription = _channel!.stream.listen(
      (data) {
        _reconnectAttempts = 0;
        final decoded = jsonDecode(data as String) as Map<String, dynamic>;
        onMessage(decoded);
      },
      onDone: () {
        onDisconnected?.call();
        _scheduleReconnect();
      },
      onError: (error) {
        onDisconnected?.call();
        _scheduleReconnect();
      },
    );

    onConnected?.call();
  }

  void _scheduleReconnect() {
    if (!_shouldReconnect) return;
    _reconnectAttempts++;
    final delay = Duration(
      milliseconds: min(
        (pow(2, _reconnectAttempts) * 500).toInt(),
        _maxReconnectDelay.inMilliseconds,
      ),
    );
    Future.delayed(delay, () {
      if (_shouldReconnect) _doConnect();
    });
  }

  void send(Map<String, dynamic> data) {
    _channel?.sink.add(jsonEncode(data));
  }

  void sendTyping(String chatId) {
    send({'type': 'typing', 'chat_id': chatId});
  }

  void sendRead(String chatId) {
    send({'type': 'read', 'chat_id': chatId});
  }

  void disconnect() {
    _shouldReconnect = false;
    _subscription?.cancel();
    _channel?.sink.close();
  }
}

typedef VoidCallback = void Function();
