class Message {
  final int rowid;
  final String guid;
  final String? text;
  final int date;
  final bool isFromMe;
  final String? sender;
  final bool hasAttachments;
  final String? chatIdentifier;

  Message({
    required this.rowid,
    required this.guid,
    this.text,
    required this.date,
    required this.isFromMe,
    this.sender,
    this.hasAttachments = false,
    this.chatIdentifier,
  });

  factory Message.fromJson(Map<String, dynamic> json) {
    return Message(
      rowid: json['rowid'] ?? 0,
      guid: json['guid'] ?? '',
      text: json['text'],
      date: json['date'] ?? json['timestamp'] ?? 0,
      isFromMe: json['is_from_me'] ?? false,
      sender: json['sender'],
      hasAttachments: json['has_attachments'] ?? false,
      chatIdentifier: json['chat_identifier'],
    );
  }

  Map<String, dynamic> toJson() => {
        'rowid': rowid,
        'guid': guid,
        'text': text,
        'date': date,
        'is_from_me': isFromMe,
        'sender': sender,
        'has_attachments': hasAttachments,
        'chat_identifier': chatIdentifier,
      };

  DateTime get dateTime {
    // macOS Messages stores dates as nanoseconds since 2001-01-01
    const macEpochOffset = 978307200;
    final seconds = date ~/ 1000000000 + macEpochOffset;
    return DateTime.fromMillisecondsSinceEpoch(seconds * 1000);
  }
}
