# Building the Android Client

## Prerequisites

- Flutter 3.x installed ([flutter.dev](https://flutter.dev/docs/get-started/install))
- Android SDK 21+ (Android 5.0+)
- An Android device or emulator

## Development

```bash
cd client
flutter pub get
flutter run
```

## Release APK

```bash
cd client
flutter build apk --release
```

The APK will be at `client/build/app/outputs/flutter-apk/app-release.apk`.

Transfer it to your phone and install (enable "Install from unknown sources" if needed).

## First Launch

1. Open the app
2. Enter your Mac relay's URL (e.g. `http://192.168.1.50:8765`)
3. Paste the auth token from the relay's startup output
4. Tap **Connect**

If the connection succeeds, you'll see your iMessage conversations.
