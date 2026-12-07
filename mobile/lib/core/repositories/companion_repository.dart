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
      // Stronger models (Pro, with voice) can take 30-60 s; the default 15 s is too short.
      options: Options(receiveTimeout: const Duration(seconds: 90)),
    );
    return Map<String, dynamic>.from(res.data as Map);
  }

  Future<void> clear() async {
    await _api.dio.post('/api/v1/companion/clear/');
  }
}
