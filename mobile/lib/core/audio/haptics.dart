import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../state/app_providers.dart';

/// Vibration patterns for game events. Respects the "Vibration" switch in settings.
enum Haptic { tap, clue, success, error, reward, ring, hangUp }

class Haptics {
  Haptics._();

  static const _channel = MethodChannel('cactus/vibrate');

  // Waveforms for the Android vibrator: timings in ms (delay, on, off, on...) and a
  // strength 0..255 for each step. Strength 0 is a pause.
  static const _patterns = <Haptic, (List<int>, List<int>)>{
    Haptic.tap: ([0, 12], [0, 90]),
    Haptic.clue: ([0, 22], [0, 140]),
    Haptic.success: ([0, 35, 90, 25], [0, 180, 0, 120]),
    Haptic.error: ([0, 70, 110, 90], [0, 255, 0, 255]),
    Haptic.reward: ([0, 30, 80, 30, 80, 60], [0, 170, 0, 200, 0, 255]),
    Haptic.ring: ([0, 400, 200, 400], [0, 255, 0, 255]),
    Haptic.hangUp: ([0, 80], [0, 230]),
  };

  static bool _nativeFailed = false;

  static void fire(WidgetRef ref, Haptic kind) {
    if (!ref.read(preferencesProvider).hapticsEnabled) return;
    play(kind);
  }

  /// Plays without checking the setting (the settings switch uses it to preview).
  static Future<void> play(Haptic kind) async {
    if (!kIsWeb && defaultTargetPlatform == TargetPlatform.android && !_nativeFailed) {
      final (timings, amplitudes) = _patterns[kind]!;
      try {
        final ok = await _channel.invokeMethod<bool>('pattern', {
          'timings': timings,
          'amplitudes': amplitudes,
        });
        if (ok == true) return;
      } on MissingPluginException {
        _nativeFailed = true;
      } catch (_) {}
    }
    await _fallback(kind);
  }

  static Future<void> _fallback(Haptic kind) async {
    try {
      switch (kind) {
        case Haptic.tap:
          await HapticFeedback.selectionClick();
        case Haptic.clue:
          await HapticFeedback.lightImpact();
        case Haptic.success:
        case Haptic.reward:
          await HapticFeedback.mediumImpact();
        case Haptic.error:
        case Haptic.hangUp:
          await HapticFeedback.heavyImpact();
        case Haptic.ring:
          await HapticFeedback.vibrate();
      }
    } catch (_) {
      // No vibrator on this device: haptics are optional.
    }
  }
}
