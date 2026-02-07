import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'providers/chat_provider.dart';
import 'providers/connection_provider.dart';
import 'screens/conversation_list_screen.dart';
import 'screens/setup_screen.dart';
import 'services/notification_service.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await NotificationService.init();
  runApp(const OpenLinkApp());
}

class OpenLinkApp extends StatelessWidget {
  const OpenLinkApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => ConnectionProvider()..loadSaved()),
        ChangeNotifierProvider(create: (_) => ChatProvider()),
      ],
      child: MaterialApp(
        title: 'OpenLink',
        theme: ThemeData(
          colorSchemeSeed: Colors.blue,
          useMaterial3: true,
        ),
        darkTheme: ThemeData(
          colorSchemeSeed: Colors.blue,
          useMaterial3: true,
          brightness: Brightness.dark,
        ),
        home: Consumer<ConnectionProvider>(
          builder: (ctx, conn, _) {
            if (conn.isConfigured) {
              return const ConversationListScreen();
            }
            return const SetupScreen();
          },
        ),
      ),
    );
  }
}
