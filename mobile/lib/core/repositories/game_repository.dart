import 'package:dio/dio.dart';

import '../network/api_client.dart';

/// The server may wait for the AI counterparty (up to ~18 s) before it answers.
final _aiTurn = Options(receiveTimeout: const Duration(seconds: 35));

class GameActionResult {
  final Map<String, dynamic> session;
  final Map<String, dynamic> extra;

  const GameActionResult({
    required this.session,
    required this.extra,
  });
}

/// Clean repository for all detective investigation sessions, forensic tools, clue spotting, and verdicts.
class GameRepository {
  final CactusApiClient _api;
  const GameRepository(this._api);

  Future<Map<String, dynamic>> startSession({
    required String lang,
    String? channel,
    String? templateId,
    bool isDaily = false,
    String? replaySessionId,
  }) async {
    final res = await _api.dio.post(
      '/api/v1/game/start/',
      data: {
        'language': lang,
        'channel': ?channel,
        'template_id': ?templateId,
        if (isDaily) 'is_daily': true,
        'replay_session_id': ?replaySessionId,
      },
      options: _aiTurn,
    );
    return Map<String, dynamic>.from(res.data['session'] as Map);
  }

  Future<GameActionResult> sendAction({
    required String sessionId,
    required String lang,
    required Map<String, dynamic> payload,
  }) async {
    final res = await _api.dio.post(
      '/api/v1/game/$sessionId/action/',
      data: {...payload, 'language': lang},
      options: _aiTurn,
    );
    return GameActionResult(
      session: Map<String, dynamic>.from(res.data['session'] as Map),
      extra: Map<String, dynamic>.from((res.data['extra'] as Map?) ?? {}),
    );
  }

  Future<Map<String, dynamic>> submitVerdict({
    required String sessionId,
    required String verdict,
    required String tacticCode,
    required int durationSeconds,
    required String lang,
  }) async {
    final res = await _api.dio.post(
      '/api/v1/game/$sessionId/verdict/',
      data: {
        'verdict': verdict,
        'tactic_code': tacticCode,
        'duration_seconds': durationSeconds,
        'language': lang,
      },
      // The server answers a repeated verdict with the stored result.
      options: Options(extra: {CactusApiClient.idempotent: true}),
    );
    return Map<String, dynamic>.from(res.data as Map);
  }
}
