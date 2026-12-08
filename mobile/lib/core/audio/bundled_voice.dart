import 'package:flutter/services.dart';

/// Caller lines of the phone-call tasks ship with the app (assets/voice/tasks/<digest>.mp3,
/// made by the backend's `record_call_lines`). The server's audio address carries the same
/// digest, so a line the app has plays at once, without a download.
class BundledVoice {
  BundledVoice._();

  static Set<String>? _assets;
  static final _digest = RegExp(r'([0-9a-f]{24})');

  /// Reads the asset list ahead of time so the first line does not wait for it.
  static Future<void> warmUp() async {
    try {
      _assets ??= (await AssetManifest.loadFromAssetBundle(rootBundle)).listAssets().toSet();
    } catch (_) {
      _assets = const {};
    }
  }

  /// AssetSource path of the recording behind a server audio address, or null.
  static Future<String?> assetFor(String audioUrl) async {
    final m = _digest.firstMatch(audioUrl);
    if (m == null) return null;
    await warmUp();
    final path = 'voice/tasks/${m.group(1)}.mp3';
    return _assets!.contains('assets/$path') ? path : null;
  }
}
