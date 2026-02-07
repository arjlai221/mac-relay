class Conversation {
  final String chatId;
  final String? displayName;
  final String? lastMessageText;
  final int lastMessageDate;
  final bool isGroup;
  final List<String> participants;
  int unreadCount;

  Conversation({
    required this.chatId,
    this.displayName,
    this.lastMessageText,
    required this.lastMessageDate,
    this.isGroup = false,
    this.participants = const [],
    this.unreadCount = 0,
  });

  factory Conversation.fromJson(Map<String, dynamic> json) {
    return Conversation(
      chatId: json['chat_id'] ?? '',
      displayName: json['display_name'],
      lastMessageText: json['last_message_text'],
      lastMessageDate: json['last_message_date'] ?? 0,
      isGroup: json['is_group'] ?? false,
      participants: List<String>.from(json['participants'] ?? []),
    );
  }

  String get title {
    if (displayName != null && displayName!.isNotEmpty) return displayName!;
    if (participants.isNotEmpty) return participants.join(', ');
    return chatId;
  }
}
