import 'dart:convert';

import 'package:dio/dio.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Last good answer of the main read-only screens (home, profile, rankings, pet, me).
///
/// Screens first draw what is stored here (instant, also offline) and then replace it with
/// the fresh server answer. Cleared on sign-in and sign-out so accounts never mix.
class ResponseCache {
  static const _prefix = 'rc1:';
  static const _cacheable = [
    '/api/v1/scenarios/',
    '/api/v1/progression/overview/',
    '/api/v1/progression/leaderboards/',
    '/api/v1/progression/achievements/',
    '/api/v1/game/history/',
    '/api/v1/companion/',
    '/api/v1/auth/me/',
  ];

  /// Request option: answer only from the cache (fails when nothing is stored).
  static const cacheOnly = 'cache_only';

  static final Map<String, dynamic> _mem = {};

  static bool isCacheable(RequestOptions o) =>
      o.method.toUpperCase() == 'GET' && _cacheable.any((p) => o.path == p || o.path.startsWith(p));

  static String keyOf(RequestOptions o) {
    final params = o.queryParameters.entries.toList()
      ..sort((a, b) => a.key.compareTo(b.key));
    return '$_prefix${o.path}?${params.map((e) => '${e.key}=${e.value}').join('&')}';
  }

  static Future<dynamic> read(RequestOptions o) async {
    final key = keyOf(o);
    if (_mem.containsKey(key)) return _mem[key];
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString(key);
    if (raw == null) return null;
    try {
      return _mem[key] = jsonDecode(raw);
    } catch (_) {
      return null;
    }
  }

  static Future<void> write(RequestOptions o, dynamic data) async {
    if (data is! Map && data is! List) return;
    final key = keyOf(o);
    _mem[key] = data;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(key, jsonEncode(data));
  }

  static Future<void> clear() async {
    _mem.clear();
    final prefs = await SharedPreferences.getInstance();
    for (final k in prefs.getKeys().where((k) => k.startsWith(_prefix)).toList()) {
      await prefs.remove(k);
    }
  }

  /// A response built from the stored answer, or null.
  static Future<Response<dynamic>?> responseFor(RequestOptions o) async {
    final data = await read(o);
    if (data == null) return null;
    return Response(
      requestOptions: o,
      data: data,
      statusCode: 200,
      extra: {'from_cache': true},
    );
  }

  static bool isOfflineError(DioException e) =>
      e.type == DioExceptionType.connectionError ||
      e.type == DioExceptionType.connectionTimeout ||
      e.type == DioExceptionType.receiveTimeout ||
      e.type == DioExceptionType.sendTimeout ||
      (e.response?.statusCode ?? 0) >= 500;
}
