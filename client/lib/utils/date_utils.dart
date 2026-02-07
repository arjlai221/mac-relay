import 'package:intl/intl.dart';

/// Convert macOS Core Data timestamp (nanoseconds since 2001-01-01) to DateTime.
DateTime fromMacTimestamp(int macDate) {
  const macEpochOffset = 978307200; // seconds between 1970 and 2001
  final seconds = macDate ~/ 1000000000 + macEpochOffset;
  return DateTime.fromMillisecondsSinceEpoch(seconds * 1000);
}

/// Format a DateTime for display in a conversation list.
String formatConversationDate(DateTime dt) {
  final now = DateTime.now();
  if (dt.year == now.year && dt.month == now.month && dt.day == now.day) {
    return DateFormat.jm().format(dt);
  }
  final diff = now.difference(dt);
  if (diff.inDays < 7) {
    return DateFormat.E().format(dt); // "Mon", "Tue", etc.
  }
  return DateFormat.MMMd().format(dt);
}
