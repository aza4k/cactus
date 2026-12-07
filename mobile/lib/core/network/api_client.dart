import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../config/app_env.dart';
import 'response_cache.dart';

class CactusApiClient {
  static const _kAccessKey = 'cactus_access_token';
  static const _kRefreshKey = 'cactus_refresh_token';
  static const _kLegacyBaseUrlKey = 'cactus_api_base_url';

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
        connectTimeout: const Duration(seconds: 12),
        receiveTimeout: const Duration(seconds: 15),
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
          // No network or the server is down: show the last good answer instead of an error.
          if (ResponseCache.isCacheable(err.requestOptions) &&
              ResponseCache.isOfflineError(err) &&
              !kDebugMode) {
            final cached = await ResponseCache.responseFor(err.requestOptions);
            if (cached != null) return handler.resolve(cached);
          }
          if (err.response?.statusCode == 401 &&
              !err.requestOptions.path.contains('/auth/refresh/') &&
              !err.requestOptions.path.contains('/auth/login/')) {
            final prefs = await SharedPreferences.getInstance();
            final refresh = prefs.getString(_kRefreshKey);
            if (refresh != null && refresh.isNotEmpty) {
              try {
                final refreshDio = Dio(BaseOptions(baseUrl: _baseUrl));
                final res = await refreshDio.post(
                  '/api/v1/auth/refresh/',
                  data: {'refresh': refresh},
                );
                final newAccess = res.data['access'] as String?;
                final newRefresh = res.data['refresh'] as String?;
                if (newAccess != null) {
                  await saveTokens(newAccess, newRefresh ?? refresh);
                  err.requestOptions.headers['Authorization'] = 'Bearer $newAccess';
                  final cloneReq = await dio.fetch(err.requestOptions);
                  return handler.resolve(cloneReq);
                }
              } catch (_) {
                await clearTokens();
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
