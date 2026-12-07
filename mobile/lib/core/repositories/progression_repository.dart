import 'package:dio/dio.dart';

import '../network/api_client.dart';
import '../network/response_cache.dart';

Options? _cacheOpts(bool cachedOnly) =>
    cachedOnly ? Options(extra: {ResponseCache.cacheOnly: true}) : null;

class HomeHubBundle {
  final Map<String, dynamic>? daily;
  final List<Map<String, dynamic>> scenarios;
  final Map<String, dynamic>? seasonalBoss;

  const HomeHubBundle({
    required this.daily,
    required this.scenarios,
    this.seasonalBoss,
  });
}

class ProfileDossierBundle {
  final Map<String, dynamic> overview;
  final List<Map<String, dynamic>> history;

  const ProfileDossierBundle({
    required this.overview,
    required this.history,
  });
}

/// Data repository for the home hub (daily challenge, curriculum, seasonal boss), the
/// progression overview, case history and teammate notifications.
class ProgressionRepository {
  final CactusApiClient _api;
  const ProgressionRepository(this._api);

  /// [cachedOnly]: the last stored answer, for an instant first paint.
  Future<HomeHubBundle> fetchHomeBundle(String lang, {bool cachedOnly = false}) async {
    final opts = _cacheOpts(cachedOnly);
    final results = await Future.wait([
      _api.dio.get('/api/v1/scenarios/daily/', queryParameters: {'lang': lang}, options: opts),
      _api.dio.get('/api/v1/scenarios/', queryParameters: {'lang': lang}, options: opts),
    ]);

    final rawDaily = results[0].data['daily'];
    final daily = rawDaily is Map ? Map<String, dynamic>.from(rawDaily) : null;

    final rawScenarios = (results[1].data['scenarios'] as List?) ?? const [];
    final scenarios = rawScenarios
        .whereType<Map>()
        .map((e) => Map<String, dynamic>.from(e))
        .toList();

    final rawBoss = results[1].data['seasonal_boss'];
    final seasonalBoss = rawBoss is Map ? Map<String, dynamic>.from(rawBoss) : null;

    return HomeHubBundle(
      daily: daily,
      scenarios: scenarios,
      seasonalBoss: seasonalBoss,
    );
  }

  /// "your teammate [name] just earned [achievement]" (unread only).
  Future<List<Map<String, dynamic>>> fetchTeammateNotifications(String lang) async {
    final res = await _api.dio.get(
      '/api/v1/progression/notifications/',
      queryParameters: {'lang': lang},
    );
    return ((res.data['notifications'] as List?) ?? const [])
        .whereType<Map>()
        .map((e) => Map<String, dynamic>.from(e))
        .toList();
  }

  Future<void> markTeammateNotificationsSeen() async {
    await _api.dio.post('/api/v1/progression/notifications/');
  }

  Future<ProfileDossierBundle> fetchProfileBundle(String lang, {bool cachedOnly = false}) async {
    final opts = _cacheOpts(cachedOnly);
    final results = await Future.wait([
      _api.dio.get('/api/v1/progression/overview/', queryParameters: {'lang': lang}, options: opts),
      _api.dio.get('/api/v1/game/history/', queryParameters: {'lang': lang}, options: opts),
    ]);

    final overview = results[0].data is Map
        ? Map<String, dynamic>.from(results[0].data as Map)
        : <String, dynamic>{};

    final rawSessions = (results[1].data['sessions'] as List?) ?? const [];
    final history = rawSessions
        .whereType<Map>()
        .map((e) => Map<String, dynamic>.from(e))
        .toList();

    return ProfileDossierBundle(overview: overview, history: history);
  }
}
