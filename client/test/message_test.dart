import 'package:flutter_test/flutter_test.dart';
import 'package:openlink/models/message.dart';

void main() {
  group('Message', () {
    test('fromJson parses correctly', () {
      final msg = Message.fromJson({
        'rowid': 42,
        'guid': 'abc-123',
        'text': 'Hello world',
        'date': 700000000000000000,
        'is_from_me': true,
        'sender': '+15551234567',
        'has_attachments': false,
      });

      expect(msg.rowid, 42);
      expect(msg.guid, 'abc-123');
      expect(msg.text, 'Hello world');
      expect(msg.isFromMe, true);
      expect(msg.sender, '+15551234567');
    });

    test('toJson roundtrips', () {
      final original = Message(
        rowid: 1,
        guid: 'test',
        text: 'hi',
        date: 700000000000000000,
        isFromMe: false,
      );
      final json = original.toJson();
      final restored = Message.fromJson(json);
      expect(restored.rowid, original.rowid);
      expect(restored.text, original.text);
    });

    test('dateTime converts mac timestamp', () {
      final msg = Message(
        rowid: 1,
        guid: 'test',
        date: 700000000000000000, // ~2023
        isFromMe: false,
      );
      final dt = msg.dateTime;
      expect(dt.year, greaterThanOrEqualTo(2023));
    });
  });

  group('Conversation', () {
    // Conversation model tests would go here
  });
}
