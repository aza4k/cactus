import 'package:audioplayers/audioplayers.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../state/app_providers.dart';
import 'haptics.dart';

/// Short UI / game sound effects (Kenney CC0 packs, see assets/sounds/sfx/LICENSE.txt).
/// Played only when the "Sound effects" preference is on.
enum Sfx {
  tap, // light selection feedback (choosing a verdict card)
  clue, // a red flag was found
  correct, // right verdict
  wrong, // wrong verdict
  complete, // case finished (after the verdict sound)
  chest, // reward chest opened
  achievement, // common / uncommon / rare achievement (soft chime)
  achievementEpic, // epic achievement
  achievementLegendary, // legendary achievement (resonant bell)
  achievementMythic, // mythic achievement (orchestral chord)
}

class SoundFx {
  SoundFx._();

  static const Map<Sfx, String> _files = {
    Sfx.tap: 'sounds/sfx/tap.wav',
    Sfx.clue: 'sounds/sfx/clue.wav',
    Sfx.correct: 'sounds/sfx/correct.wav',
    Sfx.wrong: 'sounds/sfx/wrong.wav',
    Sfx.complete: 'sounds/sfx/complete.wav',
    Sfx.chest: 'sounds/sfx/chest.wav',
    Sfx.achievement: 'sounds/sfx/achievement.wav',
    Sfx.achievementEpic: 'sounds/sfx/achievement_epic.wav',
    Sfx.achievementLegendary: 'sounds/sfx/achievement_legendary.wav',
    Sfx.achievementMythic: 'sounds/sfx/achievement_mythic.wav',
  };

  // Every sound event also vibrates (tap feedback already comes from the buttons).
  static const Map<Sfx, Haptic> _haptics = {
    Sfx.clue: Haptic.clue,
    Sfx.correct: Haptic.success,
    Sfx.wrong: Haptic.error,
    Sfx.chest: Haptic.reward,
    Sfx.achievement: Haptic.reward,
    Sfx.achievementEpic: Haptic.reward,
    Sfx.achievementLegendary: Haptic.reward,
    Sfx.achievementMythic: Haptic.reward,
  };

  // A small round-robin pool so quick successive sounds don't cut each other off.
  static final List<AudioPlayer> _pool = List.generate(3, (_) => AudioPlayer());
  static int _next = 0;

  static Sfx forRarity(String rarity) {
    switch (rarity) {
      case 'mythic':
        return Sfx.achievementMythic;
      case 'legendary':
        return Sfx.achievementLegendary;
      case 'epic':
        return Sfx.achievementEpic;
      default:
        return Sfx.achievement;
    }
  }

  /// Plays [sfx] if sound effects are enabled. Never throws.
  static Future<void> play(WidgetRef ref, Sfx sfx, {double volume = 0.8}) async {
    final haptic = _haptics[sfx];
    if (haptic != null) Haptics.fire(ref, haptic);
    if (!ref.read(preferencesProvider).soundEnabled) return;
    final player = _pool[_next];
    _next = (_next + 1) % _pool.length;
    try {
      await player.stop();
      await player.setVolume(volume);
      await player.play(AssetSource(_files[sfx]!), mode: PlayerMode.lowLatency);
    } catch (_) {
      // Missing asset or audio focus unavailable - sound is optional.
    }
  }
}
