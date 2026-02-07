import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../providers/connection_provider.dart';
import 'setup_screen.dart';

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final conn = context.watch<ConnectionProvider>();

    return Scaffold(
      appBar: AppBar(title: const Text('Settings')),
      body: ListView(
        children: [
          ListTile(
            title: const Text('Server URL'),
            subtitle: Text(conn.serverUrl ?? 'Not configured'),
          ),
          ListTile(
            title: const Text('Connection Status'),
            subtitle: Text(conn.isConnected ? 'Connected' : 'Disconnected'),
            trailing: Icon(
              conn.isConnected ? Icons.check_circle : Icons.error,
              color: conn.isConnected ? Colors.green : Colors.red,
            ),
          ),
          const Divider(),
          ListTile(
            title: const Text('Disconnect'),
            leading: const Icon(Icons.logout),
            onTap: () async {
              await conn.disconnect();
              if (context.mounted) {
                Navigator.of(context).pushAndRemoveUntil(
                  MaterialPageRoute(builder: (_) => const SetupScreen()),
                  (_) => false,
                );
              }
            },
          ),
        ],
      ),
    );
  }
}
