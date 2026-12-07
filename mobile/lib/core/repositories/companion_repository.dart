import 'dart:convert';

import 'package:dio/dio.dart';
import '../network/api_client.dart';

/// Chat with the Cactus AI companion. The server decides what the pet can do from the
/// player's Reputation (levels 0..4) and enforces the daily message budget.
class CompanionRepository {
  final CactusApiClient _api;
  const CompanionRepository(this._api);

  Future<Map<String, dynamic>> fetchState(String lang) async {
    final res = await _api.dio.get('/api/v1/companion/', queryParameters: {'lang': lang});
    return Map<String, dynamic>.from(res.data as Map);
  }

  Future<Map<String, dynamic>> send({
    required String lang,
    required String mode, // chat | check | image
    String text = '',
    String? imageBase64,
    String? imageMime,
    bool voice = false,
  }) async {
    final res = await _api.dio.post(
      '/api/v1/companion/chat/',
      data: {
        'language': lang,
        'mode': mode,
        'text': text,
        'image_base64': ?imageBase64,
        'image_mime': ?imageMime,
        'voice': voice,
      },
      // Screenshot checks and voice replies can take 30-60 s; the default 15 s is too short.
      options: Options(receiveTimeout: const Duration(seconds: 90)),
    );
    return Map<String, dynamic>.from(res.data as Map);
  }

  /// Chat reply as it is written: `{"type":"delta","text":...}` events, then one
  /// `{"type":"done", ...}` event with the saved messages and the new energy/budget.
  Stream<Map<String, dynamic>> sendStream({
    required String lang,
    required String text,
    bool voice = false,
  }) async* {
    final res = await _api.dio.post<ResponseBody>(
      '/api/v1/companion/chat/',
      data: {
        'language': lang,
        'mode': 'chat',
        'text': text,
        'voice': voice,
        'stream': true,
      },
      options: Options(
        responseType: ResponseType.stream,
        receiveTimeout: const Duration(seconds: 90),
      ),
    );
    final lines = res.data!.stream
        .cast<List<int>>()
        .transform(utf8.decoder)
        .transform(const LineSplitter());
    await for (final line in lines) {
      if (line.trim().isEmpty) continue;
      final decoded = jsonDecode(line);
      if (decoded is Map) yield Map<String, dynamic>.from(decoded);
    }
  }

  Future<void> clear() async {
    await _api.dio.post('/api/v1/companion/clear/');
  }
}
