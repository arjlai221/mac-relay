import 'package:flutter/foundation.dart';

import '../models/conversation.dart';
import '../models/message.dart';
import '../services/api_service.dart';

class ChatProvider extends ChangeNotifier {
  List<Conversation> _conversations = [];
  final Map<String, List<Message>> _messages = {};
  bool _loading = false;

  List<Conversation> get conversations => _conversations;
  bool get loading => _loading;

  List<Message> messagesFor(String chatId) => _messages[chatId] ?? [];

  Future<void> loadConversations(ApiService api) async {
    _loading = true;
    notifyListeners();

    try {
      final data = await api.getConversations();
      _conversations = data.map((j) => Conversation.fromJson(j)).toList();
    } finally {
      _loading = false;
      notifyListeners();
    }
  }

  Future<void> loadMessages(ApiService api, String chatId, {int? before}) async {
    final data = await api.getMessages(chatId, before: before);
    final msgs = data.map((j) => Message.fromJson(j)).toList();

    if (before != null) {
      _messages[chatId] = [...(_messages[chatId] ?? []), ...msgs];
    } else {
      _messages[chatId] = msgs;
    }
    notifyListeners();
  }

  void addIncomingMessage(Message msg) {
    final chatId = msg.chatIdentifier;
    if (chatId == null) return;

    _messages.putIfAbsent(chatId, () => []);
    _messages[chatId]!.insert(0, msg);

    // Update conversation preview
    final idx = _conversations.indexWhere((c) => c.chatId == chatId);
    if (idx >= 0) {
      final c = _conversations[idx];
      _conversations[idx] = Conversation(
        chatId: c.chatId,
        displayName: c.displayName,
        lastMessageText: msg.text,
        lastMessageDate: msg.date,
        isGroup: c.isGroup,
        participants: c.participants,
        unreadCount: c.unreadCount + 1,
      );
      // Move to top
      final updated = _conversations.removeAt(idx);
      _conversations.insert(0, updated);
    }
    notifyListeners();
  }
}
