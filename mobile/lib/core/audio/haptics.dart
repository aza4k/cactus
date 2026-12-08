import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../state/app_providers.dart';

/// Vibration patterns for game events. Respects the "Vibration" switch in settings.
enum Haptic { tap, clue, success, error, reward, ring, hangUp }

class Haptics {
  Haptics._();

  static Future<void> fire(WidgetRef ref, Haptic kind) async {
    if (!ref.read(preferencesProvider).hapticsEnabled) return;
    try {
      switch (kind) {
        case Haptic.tap:
          await HapticFeedback.selectionClick();
        case Haptic.clue:
          await HapticFeedback.lightImpact();
        case Haptic.success:
          await HapticFeedback.mediumImpact();
          await Future<void>.delayed(const Duration(milliseconds: 110));
          await HapticFeedback.lightImpact();
        case Haptic.error:
          await HapticFeedback.heavyImpact();
          await Future<void>.delayed(const Duration(milliseconds: 140));
          await HapticFeedback.heavyImpact();
        case Haptic.reward:
          for (final gap in const [0, 90, 90]) {
            await Future<void>.delayed(Duration(milliseconds: gap));
            await HapticFeedback.mediumImpact();
          }
        case Haptic.ring:
          await HapticFeedback.vibrate();
        case Haptic.hangUp:
          await HapticFeedback.heavyImpact();
      }
    } catch (_) {
      // No vibrator on this device: haptics are optional.
    }
  }
}
