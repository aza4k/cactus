import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../config/app_env.dart';
import 'response_cache.dart';

class CactusApiClient {
  static const _kAccessKey = 'cactus_access_token';
  static const _kRefreshKey = 'cactus_refresh_token';
  static const _kLegacyBaseUrlKey = 'cactus_api_base_url';
  static const _kAttempt = 'retry_attempt';
  static const _kAfterRefresh = 'after_refresh';

  /// Request option: the server answers a repeat of this POST with the same result,
  /// so it may be resent after a lost answer.
  static const idempotent = 'idempotent';
  static const _maxRetries = 2;

  Future<String?>? _refreshing;

  /// App language, sent as Accept-Language so server messages match the UI.
  static String language = 'ru';

  late final Dio dio;
  String _baseUrl = AppEnv.initialBaseUrl;

  String get baseUrl => _baseUrl;

  String get wsBaseUrl {
    if (_baseUrl.startsWith('https://')) {
      return _baseUrl.replaceFirst('https://', 'wss://');
    }
    return _baseUrl.replaceFirst('http://', 'ws://');
  }

  CactusApiClient() {
    dio = Dio(
      BaseOptions(
        baseUrl: _baseUrl,
        connectTimeout: const Duration(seconds: 15),
        sendTimeout: const Duration(seconds: 20),
        receiveTimeout: const Duration(seconds: 20),
        headers: {'Content-Type': 'application/json'},
      ),
    );

    dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          if (options.extra[ResponseCache.cacheOnly] == true) {
            final cached = await ResponseCache.responseFor(options);
            if (cached != null) return handler.resolve(cached);
            return handler.reject(
              DioException(requestOptions: options, message: 'not cached'),
            );
          }
          options.baseUrl = _baseUrl;
          options.headers['Accept-Language'] = language;
          final prefs = await SharedPreferences.getInstance();
          final token = prefs.getString(_kAccessKey);
          if (token != null && token.isNotEmpty) {
            options.headers['Authorization'] = 'Bearer $token';
          }
          handler.next(options);
        },
        onResponse: (response, handler) async {
          final o = response.requestOptions;
          if (response.statusCode == 200 && ResponseCache.isCacheable(o)) {
            await ResponseCache.write(o, response.data);
          }
          handler.next(response);
        },
        onError: (err, handler) async {
          final o = err.requestOptions;
          // Weak signal: try again a couple of times before giving up.
          if (_shouldRetry(err)) {
            final attempt = (o.extra[_kAttempt] as int? ?? 0) + 1;
            o.extra[_kAttempt] = attempt;
            await Future<void>.delayed(Duration(milliseconds: 700 * attempt));
            try {
              return handler.resolve(await dio.fetch(o));
            } on DioException catch (e) {
              return handler.next(e);
            }
          }
          // No network or the server is down: show the last good answer instead of an error.
          if (ResponseCache.isCacheable(o) && ResponseCache.isOfflineError(err) && !kDebugMode) {
            final cached = await ResponseCache.responseFor(o);
            if (cached != null) return handler.resolve(cached);
          }
          if (err.response?.statusCode == 401 &&
              o.extra[_kAfterRefresh] != true &&
              !o.path.contains('/auth/refresh/') &&
              !o.path.contains('/auth/login/')) {
            final newAccess = await _refreshAccess();
            if (newAccess != null) {
              o.headers['Authorization'] = 'Bearer $newAccess';
              o.extra[_kAfterRefresh] = true;
              try {
                return handler.resolve(await dio.fetch(o));
              } on DioException catch (e) {
                return handler.next(e);
              }
            }
          }

          // Silent local transport discovery in debug/local development
          if (!kIsWeb &&
              kDebugMode &&
              (err.type == DioExceptionType.connectionError ||
                  err.type == DioExceptionType.connectionTimeout) &&
              err.requestOptions.extra['retried_hosts'] != true) {
            for (final candidate in AppEnv.localDevFallbackHosts) {
              if (candidate == _baseUrl) continue;
              try {
                final probe = Dio(
                  BaseOptions(
                    baseUrl: candidate,
                    connectTimeout: const Duration(seconds: 2),
                    receiveTimeout: const Duration(seconds: 3),
                  ),
                );
                final h = await probe.get('/health/');
                if (h.statusCode == 200) {
                  _baseUrl = candidate;
                  dio.options.baseUrl = candidate;
                  err.requestOptions.baseUrl = candidate;
                  err.requestOptions.extra['retried_hosts'] = true;
                  final retryRes = await dio.fetch(err.requestOptions);
                  return handler.resolve(retryRes);
                }
              } catch (_) {}
            }
          }
          handler.next(err);
        },
      ),
    );
  }

  bool _shouldRetry(DioException e) {
    final o = e.requestOptions;
    if (o.extra[ResponseCache.cacheOnly] == true) return false;
    if ((o.extra[_kAttempt] as int? ?? 0) >= _maxRetries) return false;
    if (o.data is Stream || o.responseType == ResponseType.stream) return false;
    final safe = o.method.toUpperCase() == 'GET' || o.extra[idempotent] == true;
    switch (e.type) {
      case DioExceptionType.connectionTimeout:
        // The request never left the phone: safe to send again whatever it is.
        return true;
      case DioExceptionType.connectionError:
      case DioExceptionType.receiveTimeout:
      case DioExceptionType.sendTimeout:
        return safe;
      case DioExceptionType.badResponse:
        final code = e.response?.statusCode ?? 0;
        return safe && (code == 502 || code == 503 || code == 504);
      default:
        return false;
    }
  }

  /// One refresh at a time. The server rotates refresh tokens, so two parallel refreshes
  /// would make the second one fail and sign the player out.
  Future<String?> _refreshAccess() {
    return _refreshing ??= _doRefresh().whenComplete(() => _refreshing = null);
  }

  Future<String?> _doRefresh() async {
    final prefs = await SharedPreferences.getInstance();
    final refresh = prefs.getString(_kRefreshKey);
    if (refresh == null || refresh.isEmpty) return null;
    final refreshDio = Dio(
      BaseOptions(
        baseUrl: _baseUrl,
        connectTimeout: const Duration(seconds: 15),
        receiveTimeout: const Duration(seconds: 20),
      ),
    );
    for (var attempt = 0; attempt < 3; attempt++) {
      try {
        final res = await refreshDio.post('/api/v1/auth/refresh/', data: {'refresh': refresh});
        final newAccess = res.data['access'] as String?;
        if (newAccess == null) return null;
        await saveTokens(newAccess, (res.data['refresh'] as String?) ?? refresh);
        return newAccess;
      } on DioException catch (e) {
        final code = e.response?.statusCode;
        if (code == 400 || code == 401) {
          // The refresh token really expired: the session is over.
          await clearTokens();
          return null;
        }
        // Network trouble: keep the tokens so the player stays signed in.
        if (attempt < 2) await Future<void>.delayed(Duration(seconds: 1 + attempt));
      } catch (_) {
        return null;
      }
    }
    return null;
  }

  /// Cleans up any legacy custom URL saved by older prototype builds.
  Future<void> purgeLegacySavedUrl() async {
    final prefs = await SharedPreferences.getInstance();
    if (prefs.containsKey(_kLegacyBaseUrlKey)) {
      await prefs.remove(_kLegacyBaseUrlKey);
    }
  }

  Future<String?> getAccessToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_kAccessKey);
  }

  Future<void> saveTokens(String access, String refresh) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_kAccessKey, access);
    await prefs.setString(_kRefreshKey, refresh);
  }

  /// Stores the tokens of a fresh sign-in and drops cached data of any previous account.
  Future<void> signIn(String access, String refresh) async {
    await ResponseCache.clear();
    await saveTokens(access, refresh);
  }

  Future<void> clearTokens() async {
    await ResponseCache.clear();
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_kAccessKey);
    await prefs.remove(_kRefreshKey);
  }
}
