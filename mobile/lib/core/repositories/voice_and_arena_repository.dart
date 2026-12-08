import 'package:dio/dio.dart';

import '../network/api_client.dart';
import '../network/response_cache.dart';

/// Clean repository for Live AI Vishing voice simulation sessions.
class VoiceRepository {
  final CactusApiClient _api;
  const VoiceRepository(this._api);

  Future<Map<String, dynamic>> startCall(String lang) async {
    final res = await _api.dio.post(
      '/api/v1/voice/start/',
      // The app ships recordings of every caller line: the server makes no speech.
      data: {'language': lang, 'bundled_audio': true},
    );
    return Map<String, dynamic>.from(res.data as Map);
  }

  Future<Map<String, dynamic>> sendTurn({
    required String voiceSessionId,
    required String action,
    required int durationSeconds,
    String transcript = '',
    List<String>? reasons,
  }) async {
    final res = await _api.dio.post(
      '/api/v1/voice/$voiceSessionId/turn/',
      data: {
        'action': action,
        'transcript': transcript,
        'duration_seconds': durationSeconds,
        'bundled_audio': true,
        'reasons': ?reasons,
      },
      options: Options(receiveTimeout: const Duration(seconds: 30)),
    );
    return Map<String, dynamic>.from(res.data as Map);
  }
}

/// Clean repository for Multiplayer Squad Arena lobbies & actions.
class ArenaRepository {
  final CactusApiClient _api;
  const ArenaRepository(this._api);

  Future<Map<String, dynamic>> createLobby(String lang) async {
    final res = await _api.dio.post(
      '/api/v1/tournaments/create/',
      data: {'language': lang},
    );
    return Map<String, dynamic>.from(res.data['lobby'] as Map);
  }

  Future<Map<String, dynamic>> joinLobby({
    required String code,
    required String lang,
    bool addBot = false,
  }) async {
    final res = await _api.dio.post(
      '/api/v1/tournaments/${code.trim()}/join/',
      data: {'add_bot': addBot, 'language': lang},
    );
    return Map<String, dynamic>.from(res.data['lobby'] as Map);
  }

  Future<Map<String, dynamic>> startMatch({
    required String code,
    required String lang,
  }) async {
    final res = await _api.dio.post(
      '/api/v1/tournaments/$code/start/',
      data: {'language': lang},
    );
    return Map<String, dynamic>.from(res.data['lobby'] as Map);
  }

  Future<Map<String, dynamic>> fetchLobby({
    required String code,
    required String lang,
  }) async {
    final res = await _api.dio.get(
      '/api/v1/tournaments/${code.trim()}/',
      queryParameters: {'lang': lang},
    );
    return Map<String, dynamic>.from(res.data['lobby'] as Map);
  }

  Future<Map<String, dynamic>> sendAction({
    required String code,
    required String lang,
    required Map<String, dynamic> payload,
  }) async {
    final res = await _api.dio.post(
      '/api/v1/tournaments/$code/action/',
      data: {...payload, 'language': lang},
    );
    return Map<String, dynamic>.from(res.data['lobby'] as Map);
  }
}

/// Clean repository for Leaderboards and Achievements Cabinet.
class RankingsRepository {
  final CactusApiClient _api;
  const RankingsRepository(this._api);

  Future<Map<String, dynamic>> fetchLeaderboards(String lang, {bool cachedOnly = false}) async {
    final res = await _api.dio.get(
      '/api/v1/progression/leaderboards/',
      queryParameters: {'lang': lang},
      options: cachedOnly ? Options(extra: {ResponseCache.cacheOnly: true}) : null,
    );
    return Map<String, dynamic>.from(res.data as Map);
  }

  Future<(int unlockedCount, List<Map<String, dynamic>> items)> fetchAchievements(
    String lang,
  ) async {
    final res = await _api.dio.get(
      '/api/v1/progression/achievements/',
      queryParameters: {'lang': lang},
    );
    final unlocked = (res.data['unlocked_count'] as num?)?.toInt() ?? 0;
    final raw = (res.data['achievements'] as List?) ?? const [];
    final items =
        raw.whereType<Map>().map((e) => Map<String, dynamic>.from(e)).toList();
    return (unlocked, items);
  }
}
