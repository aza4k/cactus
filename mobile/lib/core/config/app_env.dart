/// Compile-time API endpoint configuration.
/// Pass `--dart-define=API_BASE_URL=https://api.your-domain.com` for release builds,
/// or `--dart-define=API_BASE_URL=http://10.0.2.2:8000` when testing on the Android emulator.
class AppEnv {
  static const String appName = 'Cactus';
  static const String appVersion = '1.2.1';

  static const String defaultBaseUrl = 'http://127.0.0.1:8000';

  static const String _definedBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: '',
  );

  static String get initialBaseUrl {
    if (_definedBaseUrl.isNotEmpty) {
      return _definedBaseUrl.replaceAll(RegExp(r'/+$'), '');
    }
    return defaultBaseUrl;
  }

  /// Web OAuth client id from Google Cloud; the server must list the same id in GOOGLE_CLIENT_IDS.
  /// Kept out of git: build with `--dart-define-from-file=dart_defines.json` (see dart_defines.example.json).
  /// Empty means the Google button is hidden.
  static const String googleServerClientId = String.fromEnvironment(
    'GOOGLE_SERVER_CLIENT_ID',
    defaultValue: '',
  );

  /// Local fallback hosts checked only during debug runs.
  static const List<String> localDevFallbackHosts = [
    'http://127.0.0.1:8000',
    'http://10.0.2.2:8000',
  ];
}
