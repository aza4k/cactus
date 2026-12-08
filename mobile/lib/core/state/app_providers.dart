import 'dart:async';
import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_sign_in/google_sign_in.dart';
import '../config/app_env.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../l10n/strings.dart';
import '../network/api_client.dart';
import '../network/response_cache.dart';
import '../notifications/reminders.dart';
import '../repositories/companion_repository.dart';
import '../repositories/game_repository.dart';
import '../repositories/progression_repository.dart';
import '../repositories/voice_and_arena_repository.dart';

final apiClientProvider = Provider<CactusApiClient>((ref) => CactusApiClient());

final progressionRepositoryProvider = Provider<ProgressionRepository>(
  (ref) => ProgressionRepository(ref.watch(apiClientProvider)),
);

final gameRepositoryProvider = Provider<GameRepository>(
  (ref) => GameRepository(ref.watch(apiClientProvider)),
);

final voiceRepositoryProvider = Provider<VoiceRepository>(
  (ref) => VoiceRepository(ref.watch(apiClientProvider)),
);

final arenaRepositoryProvider = Provider<ArenaRepository>(
  (ref) => ArenaRepository(ref.watch(apiClientProvider)),
);

final companionRepositoryProvider = Provider<CompanionRepository>(
  (ref) => CompanionRepository(ref.watch(apiClientProvider)),
);

final rankingsRepositoryProvider = Provider<RankingsRepository>(
  (ref) => RankingsRepository(ref.watch(apiClientProvider)),
);

class AppPreferences {
  final bool soundEnabled;
  final bool hapticsEnabled;

  const AppPreferences({
    this.soundEnabled = true,
    this.hapticsEnabled = true,
  });

  AppPreferences copyWith({bool? soundEnabled, bool? hapticsEnabled}) {
    return AppPreferences(
      soundEnabled: soundEnabled ?? this.soundEnabled,
      hapticsEnabled: hapticsEnabled ?? this.hapticsEnabled,
    );
  }
}

class PreferencesNotifier extends StateNotifier<AppPreferences> {
  PreferencesNotifier() : super(const AppPreferences()) {
    _load();
  }

  Future<void> _load() async {
    final prefs = await SharedPreferences.getInstance();
    state = AppPreferences(
      soundEnabled: prefs.getBool('cactus_sound') ?? true,
      hapticsEnabled: prefs.getBool('cactus_haptics') ?? true,
    );
  }

  Future<void> setSound(bool enabled) async {
    state = state.copyWith(soundEnabled: enabled);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool('cactus_sound', enabled);
  }

  Future<void> setHaptics(bool enabled) async {
    state = state.copyWith(hapticsEnabled: enabled);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool('cactus_haptics', enabled);
  }
}

final preferencesProvider = StateNotifierProvider<PreferencesNotifier, AppPreferences>(
  (ref) => PreferencesNotifier(),
);

/// A Google account that is not registered yet: the app asks for a username, then calls
/// [AuthNotifier.completeGoogleSignUp].
class GoogleSignUp {
  final String idToken;
  final String suggestedUsername;
  final String email;
  const GoogleSignUp({required this.idToken, required this.suggestedUsername, required this.email});
}

class LocaleNotifier extends StateNotifier<String> {
  LocaleNotifier() : super('ru') {
    _load();
  }

  Future<void> _load() async {
    final prefs = await SharedPreferences.getInstance();
    final saved = prefs.getString('cactus_lang');
    if (saved != null && ['uz', 'ru', 'en'].contains(saved)) {
      state = saved;
    }
    CactusApiClient.language = state;
  }

  Future<void> setLang(String lang) async {
    state = lang;
    CactusApiClient.language = lang;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('cactus_lang', lang);
  }
}

final localeProvider = StateNotifierProvider<LocaleNotifier, String>(
  (ref) => LocaleNotifier(),
);

class ThemeNotifier extends StateNotifier<ThemeMode> {
  ThemeNotifier() : super(ThemeMode.dark) {
    _load();
  }

  Future<void> _load() async {
    final prefs = await SharedPreferences.getInstance();
    final saved = prefs.getString('cactus_theme');
    if (saved == 'light') state = ThemeMode.light;
  }

  Future<void> setMode(ThemeMode mode) async {
    state = mode;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('cactus_theme', mode == ThemeMode.light ? 'light' : 'dark');
  }

  Future<void> toggle() async {
    await setMode(state == ThemeMode.dark ? ThemeMode.light : ThemeMode.dark);
  }
}

final themeModeProvider = StateNotifierProvider<ThemeNotifier, ThemeMode>(
  (ref) => ThemeNotifier(),
);

class AuthState {
  final bool initializing;
  final bool busy;
  final Map<String, dynamic>? user;
  final String? error;

  const AuthState({
    this.initializing = true,
    this.busy = false,
    this.user,
    this.error,
  });

  bool get isLoggedIn => user != null;
  bool get isGuest => user?['is_guest'] == true;
  Map<String, dynamic> get stats => (user?['stats'] as Map<String, dynamic>?) ?? {};
  bool get needsCalibrationQuestions =>
      isLoggedIn && !(stats['placement_completed_questions'] == true);

  AuthState copyWith({
    bool? initializing,
    bool? busy,
    Map<String, dynamic>? user,
    bool clearUser = false,
    String? error,
  }) {
    return AuthState(
      initializing: initializing ?? this.initializing,
      busy: busy ?? this.busy,
      user: clearUser ? null : (user ?? this.user),
      error: error,
    );
  }
}

class AuthNotifier extends StateNotifier<AuthState> {
  final Ref ref;
  AuthNotifier(this.ref) : super(const AuthState()) {
    bootstrap();
  }

  CactusApiClient get _api => ref.read(apiClientProvider);

  void clearError() {
    if (state.error != null) {
      state = state.copyWith(error: null);
    }
  }

  Future<void> bootstrap() async {
    await _api.purgeLegacySavedUrl();
    final token = await _api.getAccessToken();
    if (token == null || token.isEmpty) {
      state = const AuthState(initializing: false);
      return;
    }
    final lang = ref.read(localeProvider);
    // Open the app at once with the last known profile; the fresh one replaces it below.
    try {
      final cached = await _api.dio.get(
        '/api/v1/auth/me/',
        queryParameters: {'lang': lang},
        options: Options(extra: {ResponseCache.cacheOnly: true}),
      );
      state = AuthState(
        initializing: false,
        user: Map<String, dynamic>.from(cached.data['user'] as Map),
      );
    } catch (_) {}
    try {
      final res = await _api.dio.get('/api/v1/auth/me/', queryParameters: {'lang': lang});
      final u = Map<String, dynamic>.from(res.data['user'] as Map);
      state = AuthState(initializing: false, user: u);
    } on DioException catch (e) {
      final code = e.response?.statusCode;
      if (code == 401 || code == 403) {
        // The session really ended (refresh failed too): sign out.
        await _api.clearTokens();
        state = const AuthState(initializing: false);
      } else if (state.initializing) {
        // Slow or no network and nothing cached: keep the tokens for the next try.
        state = const AuthState(initializing: false);
      }
    } catch (_) {
      if (state.initializing) state = const AuthState(initializing: false);
    }
  }

  Future<void> refreshMe() async {
    if (!state.isLoggedIn) return;
    try {
      final lang = ref.read(localeProvider);
      final res = await _api.dio.get('/api/v1/auth/me/', queryParameters: {'lang': lang});
      state = state.copyWith(user: Map<String, dynamic>.from(res.data['user'] as Map));
    } catch (_) {}
  }

  void updateUserMap(Map<String, dynamic> updatedUser) {
    state = state.copyWith(user: updatedUser, error: null);
  }

  Future<bool> updateProfile({
    String? displayName,
    String? inviteCode,
    bool? isPrivateProfile,
    String? language,
    String? themePreference,
    String? avatarSeed,
  }) async {
    if (!state.isLoggedIn) return false;
    try {
      final payload = <String, dynamic>{
        if (displayName != null) 'display_name': displayName.trim(),
        if (inviteCode != null && inviteCode.trim().isNotEmpty)
          'invite_code': inviteCode.trim(),
        'is_private_profile': ?isPrivateProfile,
        'language': ?language,
        'theme_preference': ?themePreference,
        'avatar_seed': ?avatarSeed,
      };
      final res = await _api.dio.patch('/api/v1/auth/me/', data: payload);
      final u = Map<String, dynamic>.from(res.data['user'] as Map);
      state = state.copyWith(user: u, error: null);
      return true;
    } catch (e) {
      final lang = ref.read(localeProvider);
      state = state.copyWith(error: _extractErr(e, lang));
      return false;
    }
  }

  Future<bool> login(String identifier, String password) async {
    state = state.copyWith(busy: true, error: null);
    final lang = ref.read(localeProvider);
    try {
      final res = await _api.dio.post(
        '/api/v1/auth/login/',
        data: {'identifier': identifier, 'password': password},
      );
      final tokens = res.data['tokens'] as Map;
      await _api.signIn(tokens['access'] as String, tokens['refresh'] as String);
      final userMap = Map<String, dynamic>.from(res.data['user'] as Map);
      if (userMap['language'] is String) {
        ref.read(localeProvider.notifier).setLang(userMap['language'] as String);
      }
      state = AuthState(initializing: false, busy: false, user: userMap);
      return true;
    } catch (e) {
      state = state.copyWith(busy: false, error: _extractErr(e, lang));
      return false;
    }
  }

  static bool _googleReady = false;

  /// Google one-tap sign-in. Returns null when signed in, a [GoogleSignUp] when the account is
  /// new and needs a username, or throws nothing: errors land in `state.error`.
  Future<GoogleSignUp?> signInWithGoogle() async {
    state = state.copyWith(busy: true, error: null);
    final lang = ref.read(localeProvider);
    try {
      final google = GoogleSignIn.instance;
      if (!_googleReady) {
        await google.initialize(serverClientId: AppEnv.googleServerClientId);
        _googleReady = true;
      }
      final account = await google.authenticate();
      final idToken = account.authentication.idToken;
      if (idToken == null) throw StateError('no id token');
      final pending = await _googleExchange(idToken, lang);
      return pending;
    } on GoogleSignInException catch (e) {
      // Android reports a rejected sign-in ("[16] Account reauth failed": wrong SHA-1, app not
      // published for this account) as "canceled" too, so only a real user cancel stays silent.
      final desc = e.description ?? '';
      final userClosed = e.code == GoogleSignInExceptionCode.canceled &&
          desc.toLowerCase().contains('cancel') &&
          !desc.contains('[16]');
      state = state.copyWith(
        busy: false,
        error: userClosed ? null : '${S.tr(lang, 'google_failed')}${desc.isEmpty ? '' : '\n$desc'}',
      );
      return null;
    } catch (e) {
      state = state.copyWith(busy: false, error: _extractErr(e, lang));
      return null;
    }
  }

  /// Finishes a new Google account with the chosen username. True when signed in.
  Future<bool> completeGoogleSignUp(GoogleSignUp pending, String username) async {
    state = state.copyWith(busy: true, error: null);
    final lang = ref.read(localeProvider);
    try {
      final again = await _googleExchange(pending.idToken, lang, username: username.trim());
      return again == null && state.isLoggedIn;
    } catch (e) {
      state = state.copyWith(busy: false, error: _extractErr(e, lang));
      return false;
    }
  }

  Future<GoogleSignUp?> _googleExchange(String idToken, String lang, {String? username}) async {
    final res = await _api.dio.post(
      '/api/v1/auth/google/',
      data: {'id_token': idToken, 'language': lang, 'username': ?username},
    );
    final data = Map<String, dynamic>.from(res.data as Map);
    if (data['needs_username'] == true) {
      state = state.copyWith(busy: false);
      return GoogleSignUp(
        idToken: idToken,
        suggestedUsername: data['suggested_username']?.toString() ?? '',
        email: data['email']?.toString() ?? '',
      );
    }
    final tokens = data['tokens'] as Map;
    await _api.signIn(tokens['access'] as String, tokens['refresh'] as String);
    final userMap = Map<String, dynamic>.from(data['user'] as Map);
    state = AuthState(initializing: false, busy: false, user: userMap);
    return null;
  }

  Future<bool> register({
    required String username,
    required String email,
    required String password,
    String inviteCode = '',
  }) async {
    state = state.copyWith(busy: true, error: null);
    final lang = ref.read(localeProvider);
    try {
      final res = await _api.dio.post(
        '/api/v1/auth/register/',
        data: {
          'username': username,
          'email': email,
          'password': password,
          'language': lang,
          'invite_code': inviteCode,
        },
      );
      final tokens = res.data['tokens'] as Map;
      await _api.signIn(tokens['access'] as String, tokens['refresh'] as String);
      state = AuthState(
        initializing: false,
        busy: false,
        user: Map<String, dynamic>.from(res.data['user'] as Map),
      );
      return true;
    } catch (e) {
      state = state.copyWith(busy: false, error: _extractErr(e, lang));
      return false;
    }
  }

  Future<void> logout() async {
    await _api.clearTokens();
    unawaited(Reminders.clear());
    if (_googleReady) {
      try {
        await GoogleSignIn.instance.signOut();
      } catch (_) {}
    }
    state = const AuthState(initializing: false);
  }

  /// Permanently deletes the account and all its game data on the server (Google Play
  /// requirement). Registered accounts confirm with their password; guests need none.
  /// Returns null on success, otherwise an error message.
  Future<String?> deleteAccount({String? password, required String lang}) async {
    try {
      await _api.dio.delete(
        '/api/v1/auth/me/',
        data: {'password': ?password, 'language': lang},
      );
      await _api.clearTokens();
      state = const AuthState(initializing: false);
      return null;
    } catch (e) {
      return _extractErr(e, lang);
    }
  }

  String _extractErr(Object e, String lang) {
    try {
      final dynamic de = e;
      final statusCode = de.response?.statusCode;
      final data = de.response?.data;
      if (data is Map) {
        if (data['detail'] != null) return data['detail'].toString();
        if (data.values.isNotEmpty) {
          final firstVal = data.values.first;
          if (firstVal is List && firstVal.isNotEmpty) {
            return firstVal.first.toString();
          }
          return firstVal.toString();
        }
      }
      if (statusCode != null) {
        return 'HTTP $statusCode';
      }
    } catch (_) {}
    return S.tr(lang, 'err_network_clean');
  }
}

final authProvider = StateNotifierProvider<AuthNotifier, AuthState>(
  (ref) => AuthNotifier(ref),
);

/// Global queue for Achievement Unlock Overlays.
class UnlockedTrophyQueueNotifier extends StateNotifier<List<Map<String, dynamic>>> {
  UnlockedTrophyQueueNotifier() : super(const []);

  void enqueueAll(List<dynamic> rawItems) {
    if (rawItems.isEmpty) return;
    final mapped = rawItems.map((e) => Map<String, dynamic>.from(e as Map)).toList();
    state = [...state, ...mapped];
  }

  void dismissFirst() {
    if (state.isEmpty) return;
    state = state.sublist(1);
  }
}

final unlockedTrophyQueueProvider =
    StateNotifierProvider<UnlockedTrophyQueueNotifier, List<Map<String, dynamic>>>(
  (ref) => UnlockedTrophyQueueNotifier(),
);

/// Gamification & Cactus Robot Pet Companion State.
class CactusCompanionState {
  final int hearts; // 0..5
  final int maxHearts;
  final int petEnergy; // 0..100
  final String equippedOutfit; // wave, detective, cool, shield, crown, idea
  final Set<String> claimedChests;
  final int interactionsCount;
  final Map<String, int> stars; // best 1..3 star rating per scenario id
  /// When the next heart comes back; null while hearts are full.
  final DateTime? nextHeartAt;

  const CactusCompanionState({
    this.hearts = 5,
    this.maxHearts = 5,
    this.petEnergy = 88,
    this.equippedOutfit = 'wave',
    this.claimedChests = const {},
    this.interactionsCount = 0,
    this.stars = const {},
    this.nextHeartAt,
  });

  CactusCompanionState copyWith({
    int? hearts,
    int? petEnergy,
    String? equippedOutfit,
    Set<String>? claimedChests,
    int? interactionsCount,
    Map<String, int>? stars,
    DateTime? Function()? nextHeartAt,
  }) {
    return CactusCompanionState(
      hearts: hearts ?? this.hearts,
      maxHearts: maxHearts,
      petEnergy: petEnergy ?? this.petEnergy,
      equippedOutfit: equippedOutfit ?? this.equippedOutfit,
      claimedChests: claimedChests ?? this.claimedChests,
      interactionsCount: interactionsCount ?? this.interactionsCount,
      stars: stars ?? this.stars,
      nextHeartAt: nextHeartAt != null ? nextHeartAt() : this.nextHeartAt,
    );
  }
}

class CactusCompanionNotifier extends StateNotifier<CactusCompanionState> {
  CactusCompanionNotifier() : super(const CactusCompanionState()) {
    _load();
  }

  /// A lost heart comes back after this long, one at a time, up to the maximum.
  static const heartRegen = Duration(hours: 4);
  Timer? _regenTimer;

  @override
  void dispose() {
    _regenTimer?.cancel();
    super.dispose();
  }

  /// Gives back the hearts that came back since [CactusCompanionState.nextHeartAt]
  /// and arms a timer for the next one while the app is open.
  void _applyRegen() {
    _regenTimer?.cancel();
    var hearts = state.hearts;
    var next = state.nextHeartAt;
    if (hearts >= state.maxHearts) {
      next = null;
    } else {
      final now = DateTime.now();
      next ??= now.add(heartRegen);
      while (hearts < state.maxHearts && !next!.isAfter(now)) {
        hearts++;
        next = next.add(heartRegen);
      }
      if (hearts >= state.maxHearts) next = null;
    }
    if (hearts != state.hearts || next != state.nextHeartAt) {
      state = state.copyWith(hearts: hearts, nextHeartAt: () => next);
      _persist();
    }
    if (next != null) {
      final wait = next.difference(DateTime.now());
      _regenTimer = Timer(wait.isNegative ? Duration.zero : wait, _applyRegen);
    }
  }

  Future<void> _load() async {
    final prefs = await SharedPreferences.getInstance();
    final hearts = (prefs.getInt('cactus_hearts') ?? 5).clamp(0, 5);
    final energy = (prefs.getInt('cactus_pet_energy') ?? 88).clamp(20, 100);
    final taps = prefs.getInt('cactus_pet_taps') ?? 0;
    var outfit = prefs.getString('cactus_pet_outfit') ?? 'wave';
    if (taps == 0 && outfit == 'detective') {
      outfit = 'wave';
    }
    final chests = (prefs.getStringList('cactus_claimed_chests') ?? const <String>[]).toSet();
    final stars = <String, int>{};
    for (final entry in prefs.getStringList('cactus_stars') ?? const <String>[]) {
      final idx = entry.lastIndexOf(':');
      if (idx <= 0) continue;
      final v = int.tryParse(entry.substring(idx + 1));
      if (v != null) stars[entry.substring(0, idx)] = v.clamp(1, 3);
    }
    final regenMs = prefs.getInt('cactus_hearts_next_at');
    state = CactusCompanionState(
      hearts: hearts,
      petEnergy: energy,
      equippedOutfit: outfit,
      claimedChests: chests,
      interactionsCount: taps,
      stars: stars,
      nextHeartAt: regenMs == null ? null : DateTime.fromMillisecondsSinceEpoch(regenMs),
    );
    _applyRegen();
  }

  Future<void> recordStars(String scenarioId, int stars) async {
    if (scenarioId.isEmpty) return;
    final best = stars.clamp(1, 3);
    if ((state.stars[scenarioId] ?? 0) >= best) return;
    state = state.copyWith(stars: {...state.stars, scenarioId: best});
    await _persist();
  }

  Future<void> _persist() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setInt('cactus_hearts', state.hearts);
    await prefs.setInt('cactus_pet_energy', state.petEnergy);
    await prefs.setString('cactus_pet_outfit', state.equippedOutfit);
    await prefs.setStringList('cactus_claimed_chests', state.claimedChests.toList());
    await prefs.setInt('cactus_pet_taps', state.interactionsCount);
    await prefs.setStringList(
      'cactus_stars',
      state.stars.entries.map((e) => '${e.key}:${e.value}').toList(),
    );
    final next = state.nextHeartAt;
    if (next == null) {
      await prefs.remove('cactus_hearts_next_at');
    } else {
      await prefs.setInt('cactus_hearts_next_at', next.millisecondsSinceEpoch);
    }
  }

  Future<void> loseHeart() async {
    _applyRegen();
    final hearts = (state.hearts - 1).clamp(0, state.maxHearts);
    // The clock starts with the first lost heart; later losses wait their turn behind it.
    state = state.copyWith(
      hearts: hearts,
      nextHeartAt: () => state.nextHeartAt ?? DateTime.now().add(heartRegen),
    );
    await _persist();
    _applyRegen();
  }

  Future<void> refillHearts([int count = 5]) async {
    final hearts = (state.hearts + count).clamp(0, state.maxHearts);
    state = state.copyWith(hearts: hearts);
    _applyRegen();
    await _persist();
  }

  /// Mirrors the server-side Cactus energy (0..100 %) for the nav icon glow.
  Future<void> syncPetEnergy(int energy, int max) async {
    final pct = max <= 0 ? 0 : (energy * 100 / max).round().clamp(0, 100);
    if (pct == state.petEnergy) return;
    state = state.copyWith(petEnergy: pct);
    await _persist();
  }

  Future<void> equipOutfit(String outfit) async {
    state = state.copyWith(equippedOutfit: outfit);
    await _persist();
  }

  Future<void> claimChest(String chestId) async {
    if (state.claimedChests.contains(chestId)) return;
    final updated = {...state.claimedChests, chestId};
    state = state.copyWith(
      claimedChests: updated,
      hearts: state.maxHearts,
      petEnergy: 100,
      nextHeartAt: () => null,
    );
    _regenTimer?.cancel();
    await _persist();
  }
}

final cactusCompanionProvider =
    StateNotifierProvider<CactusCompanionNotifier, CactusCompanionState>(
  (ref) => CactusCompanionNotifier(),
);
