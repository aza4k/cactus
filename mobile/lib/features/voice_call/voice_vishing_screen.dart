import 'dart:async';
import 'dart:math' as math;
import 'package:audioplayers/audioplayers.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:speech_to_text/speech_to_text.dart' as stt;
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_vectors.dart';
import '../../core/widgets/cactus_widgets.dart';

class VoiceVishingScreen extends ConsumerStatefulWidget {
  const VoiceVishingScreen({super.key});

  @override
  ConsumerState<VoiceVishingScreen> createState() => _VoiceVishingScreenState();
}

class _VoiceVishingScreenState extends ConsumerState<VoiceVishingScreen> {
  int _phase = 0; // 0 = incoming call, 1 = active call, 2 = result
  String? _voiceId;
  // Filled from the server while the phone is ringing (each call is a different caller).
  String _callerName = '';
  String _callerRole = '';
  String _callerNumber = '';
  List<String> _quickReplies = const [];
  Map<String, dynamic>? _prepared;
  Future<Map<String, dynamic>>? _preparing;
  String _latestCallerText = '';
  bool _busy = false;

  final AudioPlayer _player = AudioPlayer();
  final FlutterTts _fallbackTts = FlutterTts();
  final stt.SpeechToText _speech = stt.SpeechToText();
  final _inputCtrl = TextEditingController();

  bool _aiSpeaking = false;
  bool _listening = false;
  int _seconds = 0;
  Timer? _timer;
  Map<String, dynamic>? _outcome;

  @override
  void initState() {
    super.initState();
    _player.onPlayerStateChanged.listen((s) {
      if (mounted) setState(() => _aiSpeaking = s == PlayerState.playing);
    });
    WidgetsBinding.instance.addPostFrameCallback((_) => _prepareCall());
  }

  /// Starts the call on the server while the phone rings, so the incoming screen shows
  /// the real caller and the opening line is ready the moment the player answers.
  Future<Map<String, dynamic>> _prepareCall() {
    return _preparing ??= () async {
      final d = await ref
          .read(voiceRepositoryProvider)
          .startCall(ref.read(localeProvider));
      if (mounted) {
        setState(() {
          _prepared = d;
          _applyCaller(d);
        });
      }
      return d;
    }();
  }

  void _applyCaller(Map<String, dynamic> d) {
    _callerName = (d['caller_name'] ?? '').toString();
    _callerRole = (d['caller_role'] ?? '').toString();
    _callerNumber = (d['caller_number'] ?? '').toString();
    _quickReplies = ((d['quick_replies'] as List?) ?? const [])
        .map((e) => e.toString())
        .toList();
  }

  @override
  void dispose() {
    _timer?.cancel();
    _player.dispose();
    _fallbackTts.stop();
    _speech.stop();
    _inputCtrl.dispose();
    super.dispose();
  }

  void _showToast(String msg) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).clearSnackBars();
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        duration: const Duration(milliseconds: 1600),
        behavior: SnackBarBehavior.floating,
        backgroundColor: CactusColors.darkSurface2,
        content: Text(
          msg,
          style: const TextStyle(
            color: Colors.white,
            fontWeight: FontWeight.w600,
            fontSize: 13,
          ),
        ),
      ),
    );
  }

  Future<void> _safeStopAudio() async {
    if (_aiSpeaking) {
      try {
        await _player.stop().timeout(const Duration(milliseconds: 400));
      } catch (_) {}
    }
    try {
      await _fallbackTts.stop().timeout(const Duration(milliseconds: 300));
    } catch (_) {}
  }

  Future<void> _playCallerVoice(
    String? relAudioUrl,
    String text,
    String lang,
  ) async {
    if (!ref.read(preferencesProvider).soundEnabled) return;
    if (relAudioUrl != null && relAudioUrl.isNotEmpty) {
      try {
        if (_aiSpeaking) {
          try {
            await _player.stop().timeout(const Duration(milliseconds: 300));
          } catch (_) {}
        }
        final api = ref.read(apiClientProvider);
        final fullUrl = relAudioUrl.startsWith('http')
            ? relAudioUrl
            : '${api.baseUrl}$relAudioUrl';
        await _player.play(UrlSource(fullUrl));
        return;
      } catch (_) {}
    }
    try {
      await _fallbackTts.setLanguage(
        lang == 'ru' ? 'ru-RU' : (lang == 'en' ? 'en-US' : 'uz-UZ'),
      );
      await _fallbackTts.setSpeechRate(kIsWeb ? 0.95 : 0.52);
      await _fallbackTts.speak(text);
    } catch (_) {}
  }

  Future<void> _answerCall() async {
    setState(() => _busy = true);
    final lang = ref.read(localeProvider);
    try {
      Map<String, dynamic> d;
      try {
        d = _prepared ?? await _prepareCall();
      } catch (_) {
        // The ringing-time request failed (e.g. offline for a moment): try once more.
        _preparing = null;
        d = await _prepareCall();
      }
      if (!mounted) return;
      setState(() {
        _voiceId = d['voice_session_id'].toString();
        _applyCaller(d);
        _latestCallerText = d['opening_line'].toString();
        _phase = 1;
        _busy = false;
      });

      _playCallerVoice(d['audio_url']?.toString(), _latestCallerText, lang);
      _timer = Timer.periodic(const Duration(seconds: 1), (_) {
        if (mounted && _phase == 1) setState(() => _seconds++);
      });
    } catch (_) {
      if (mounted) {
        setState(() => _busy = false);
        _showToast(S.tr(lang, 'err_network_clean'));
      }
    }
  }

  Future<void> _toggleMic() async {
    final lang = ref.read(localeProvider);
    if (_listening) {
      await _speech.stop();
      setState(() => _listening = false);
      return;
    }
    try {
      final ok = await _speech.initialize();
      if (ok) {
        await _safeStopAudio();
        setState(() => _listening = true);
        await _speech.listen(
          onResult: (val) {
            if (val.finalResult && val.recognizedWords.trim().isNotEmpty) {
              setState(() => _listening = false);
              _sendTurn('speech', transcript: val.recognizedWords.trim());
            }
          },
        );
      } else {
        _showToast(S.tr(lang, 'mic_unavailable'));
      }
    } catch (_) {
      _showToast(S.tr(lang, 'mic_unavailable'));
    }
  }

  Future<void> _sendTurn(String action, {String transcript = ''}) async {
    if (_voiceId == null || _busy) return;
    setState(() => _busy = true);
    final lang = ref.read(localeProvider);
    try {
      final d = await ref.read(voiceRepositoryProvider).sendTurn(
            voiceSessionId: _voiceId!,
            action: action,
            transcript: transcript,
            durationSeconds: _seconds,
          );
      if (d['completed'] == true) {
        _timer?.cancel();
        if (d['user'] is Map) {
          ref
              .read(authProvider.notifier)
              .updateUserMap(Map<String, dynamic>.from(d['user'] as Map));
        }
        if (mounted) {
          setState(() {
            _outcome = d;
            _phase = 2;
            _busy = false;
          });
        }
        unawaited(_safeStopAudio());
        return;
      }

      final reply = (d['reply'] ?? '').toString();
      if (mounted) {
        setState(() {
          if (reply.isNotEmpty) _latestCallerText = reply;
          _busy = false;
        });
        if (reply.isNotEmpty) {
          _playCallerVoice(d['audio_url']?.toString(), reply, lang);
        }
      }
    } catch (_) {
      if (mounted) {
        setState(() => _busy = false);
        _showToast(S.tr(lang, 'err_network_clean'));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);

    // PHASE 2: Call Result Bento Debrief (adapts to user's Light/Dark theme)
    if (_phase == 2 && _outcome != null) {
      final pal = CactusPalette.of(context);
      final breached = _outcome!['breached'] == true;
      return Scaffold(
        body: SafeArea(
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 440),
              child: Padding(
                padding: const EdgeInsets.all(22),
                child: CactusCard(
                  glowLime: !breached,
                  borderColor: breached ? CactusColors.danger : pal.accentInk,
                  padding: const EdgeInsets.all(24),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      CactusTrophyVector(
                        size: 78,
                        accent:
                            breached ? CactusColors.danger : CactusColors.lime,
                      ),
                      const SizedBox(height: 16),
                      Text(
                        breached
                            ? S.tr(lang, 'call_lost')
                            : S.tr(lang, 'call_won'),
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          fontSize: 22,
                          fontWeight: FontWeight.w800,
                          color: breached ? CactusColors.danger : pal.accentInk,
                        ),
                      ),
                      if (!breached) ...[
                        const SizedBox(height: 12),
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 14,
                            vertical: 7,
                          ),
                          decoration: BoxDecoration(
                            color: pal.accentSubtle,
                            borderRadius: BorderRadius.circular(99),
                          ),
                          child: Text(
                            '+${_outcome!['resilience_gained']} ${S.tr(lang, 'stat_resilience')}',
                            style: CactusTheme.mono(
                              size: 12,
                              weight: FontWeight.w800,
                              color: pal.accentInk,
                            ),
                          ),
                        ),
                      ],
                      const SizedBox(height: 22),
                      CactusButton(
                        label: S.tr(lang, 'close'),
                        onPressed: () => Navigator.pop(context),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        ),
      );
    }

    // PHASES 0 & 1: Authentic Smartphone Dark Call Interface (always crisp dark contrast)
    return Theme(
      data: CactusTheme.build(Brightness.dark),
      child: Builder(
        builder: (darkCtx) {
          if (_phase == 0) {
            return Scaffold(
              backgroundColor: CactusColors.darkCanvas,
              body: SafeArea(
                child: Center(
                  child: ConstrainedBox(
                    constraints: const BoxConstraints(maxWidth: 460),
                    child: Padding(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 28,
                        vertical: 36,
                      ),
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Column(
                            children: [
                              Text(
                                S.tr(lang, 'incoming_call'),
                                style: const TextStyle(
                                  color: CactusColors.lime,
                                  fontSize: 13.5,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                              const SizedBox(height: 28),
                              Stack(
                                alignment: Alignment.center,
                                children: [
                                  Container(
                                    width: 146,
                                    height: 146,
                                    decoration: BoxDecoration(
                                      shape: BoxShape.circle,
                                      border: Border.all(
                                        color: CactusColors.lime
                                            .withValues(alpha: 0.25),
                                        width: 2,
                                      ),
                                    ),
                                  )
                                      .animate(onPlay: (c) => c.repeat())
                                      .scale(
                                        begin: const Offset(0.88, 0.88),
                                        end: const Offset(1.15, 1.15),
                                        duration: 1400.ms,
                                      )
                                      .fadeOut(duration: 1400.ms),
                                  SegmentedAvatarRing(
                                    avatarSeed: _callerName.isEmpty ? '?' : _callerName,
                                    label: _callerName.isEmpty ? '?' : _callerName,
                                    size: 112,
                                    badgeMetal: 'lime',
                                  ),
                                ],
                              ),
                              const SizedBox(height: 20),
                              Text(
                                _callerName.isEmpty
                                    ? S.tr(lang, 'unknown_caller')
                                    : _callerName,
                                style: const TextStyle(
                                  color: Colors.white,
                                  fontSize: 27,
                                  fontWeight: FontWeight.w800,
                                  letterSpacing: -0.6,
                                ),
                              ),
                              const SizedBox(height: 6),
                              Text(
                                _callerNumber,
                                style: CactusTheme.mono(
                                  size: 13,
                                  color: CactusColors.warning,
                                ),
                              ),
                            ],
                          ),
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                            children: [
                              _CallCircleBtn(
                                icon: LucideIcons.phoneOff,
                                label: S.tr(lang, 'decline'),
                                bg: CactusColors.danger,
                                fg: Colors.white,
                                onTap: () => Navigator.pop(context),
                              ),
                              _CallCircleBtn(
                                icon: LucideIcons.phone,
                                label: S.tr(lang, 'accept'),
                                bg: CactusColors.lime,
                                fg: const Color(0xFF0E1109),
                                loading: _busy,
                                onTap: _answerCall,
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
            );
          }

          final quickChips = _quickReplies.isNotEmpty
              ? _quickReplies
              : [
                  S.tr(lang, 'voice_quick_1'),
                  S.tr(lang, 'voice_quick_2'),
                  S.tr(lang, 'voice_quick_3'),
                ];

          return Scaffold(
            backgroundColor: CactusColors.darkCanvas,
            body: SafeArea(
              child: Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 480),
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(18, 12, 18, 18),
                    child: Column(
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            CactusPressable(
                              onTap: () => Navigator.pop(context),
                              child: Container(
                                width: 38,
                                height: 38,
                                decoration: BoxDecoration(
                                  color: CactusColors.darkSurface1,
                                  shape: BoxShape.circle,
                                  border: Border.all(
                                    color: CactusColors.darkBorder,
                                  ),
                                ),
                                child: const Icon(
                                  LucideIcons.chevronDown,
                                  color: Colors.white,
                                  size: 18,
                                ),
                              ),
                            ),
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 12,
                                vertical: 6,
                              ),
                              decoration: BoxDecoration(
                                color: CactusColors.limeSubtle,
                                borderRadius: BorderRadius.circular(99),
                              ),
                              child: Text(
                                '${(_seconds ~/ 60).toString().padLeft(2, '0')}:${(_seconds % 60).toString().padLeft(2, '0')}',
                                style: CactusTheme.mono(
                                  size: 13,
                                  weight: FontWeight.w800,
                                  color: CactusColors.lime,
                                ),
                              ),
                            ),
                            const SizedBox(width: 38),
                          ],
                        ),
                        const SizedBox(height: 14),
                        SegmentedAvatarRing(
                          avatarSeed: _callerName,
                          label: _callerName,
                          size: 86,
                          badgeMetal: 'lime',
                        ),
                        const SizedBox(height: 10),
                        Text(
                          _callerName,
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 21,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                        if (_callerRole.isNotEmpty)
                          Text(
                            _callerRole,
                            style: const TextStyle(
                              color: CactusColors.darkInkMuted,
                              fontSize: 12.5,
                            ),
                          ),
                        const SizedBox(height: 14),
                        SizedBox(
                          height: 36,
                          child: Row(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: List.generate(20, (i) {
                              final activeWave = _aiSpeaking || _listening;
                              final h = activeWave
                                  ? 8.0 +
                                      24.0 *
                                          (0.5 +
                                              0.5 *
                                                  math.sin(
                                                    _seconds * 2.4 + i * 0.9,
                                                  ))
                                  : 6.0;
                              return AnimatedContainer(
                                duration: const Duration(milliseconds: 180),
                                width: 4,
                                height: h,
                                margin: const EdgeInsets.symmetric(
                                  horizontal: 2.5,
                                ),
                                decoration: BoxDecoration(
                                  color: _listening
                                      ? CactusColors.danger
                                      : CactusColors.lime,
                                  borderRadius: BorderRadius.circular(99),
                                ),
                              );
                            }),
                          ),
                        ),
                        const SizedBox(height: 12),
                        Expanded(
                          child: Container(
                            width: double.infinity,
                            padding: const EdgeInsets.all(18),
                            decoration: BoxDecoration(
                              color: CactusColors.darkSurface1,
                              borderRadius: BorderRadius.circular(24),
                              border: Border.all(
                                color: CactusColors.darkBorder,
                              ),
                            ),
                            child: SingleChildScrollView(
                              child: CoercionHighlightedText(
                                text: _latestCallerText,
                                highlightEnabled: true,
                                style: const TextStyle(
                                  color: Colors.white,
                                  fontSize: 16,
                                  fontWeight: FontWeight.w600,
                                  height: 1.45,
                                ),
                              ),
                            ),
                          ),
                        ),
                        const SizedBox(height: 12),
                        // Wrap (not a horizontal list) so every quick reply stays fully
                        // visible on narrow screens instead of being clipped at the edge.
                        Wrap(
                          alignment: WrapAlignment.center,
                          spacing: 8,
                          runSpacing: 8,
                          children: [
                            for (final chip in quickChips)
                              CactusPressable(
                                onTap: _busy
                                    ? null
                                    : () => _sendTurn(
                                          'speech',
                                          transcript: chip,
                                        ),
                                child: Container(
                                  padding: const EdgeInsets.symmetric(
                                    horizontal: 13,
                                    vertical: 8,
                                  ),
                                  decoration: BoxDecoration(
                                    color: CactusColors.darkSurface2,
                                    borderRadius: BorderRadius.circular(99),
                                    border: Border.all(
                                      color: CactusColors.darkBorder,
                                    ),
                                  ),
                                  child: Text(
                                    chip,
                                    textAlign: TextAlign.center,
                                    style: const TextStyle(
                                      color: Colors.white,
                                      fontSize: 12,
                                      fontWeight: FontWeight.w600,
                                    ),
                                  ),
                                ),
                              ),
                          ],
                        ),
                        const SizedBox(height: 10),
                        Row(
                          children: [
                            Expanded(
                              child: CactusButton(
                                label: S.tr(lang, 'ask_code_word'),
                                icon: LucideIcons.keyRound,
                                isPrimary: false,
                                compact: true,
                                onPressed: () => _sendTurn('tool_password'),
                              ),
                            ),
                            const SizedBox(width: 8),
                            Expanded(
                              child: CactusButton(
                                label: S.tr(lang, 'official_callback'),
                                icon: LucideIcons.phoneForwarded,
                                isPrimary: false,
                                compact: true,
                                onPressed: () => _sendTurn('tool_callback'),
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 10),
                        Row(
                          children: [
                            CactusPressable(
                              onTap: _toggleMic,
                              child: Container(
                                width: 48,
                                height: 48,
                                decoration: BoxDecoration(
                                  color: _listening
                                      ? CactusColors.danger
                                      : CactusColors.darkSurface2,
                                  shape: BoxShape.circle,
                                ),
                                child: Icon(
                                  _listening
                                      ? LucideIcons.micOff
                                      : LucideIcons.mic,
                                  size: 20,
                                  color: Colors.white,
                                ),
                              ),
                            ),
                            const SizedBox(width: 8),
                            Expanded(
                              child: TextField(
                                controller: _inputCtrl,
                                style: const TextStyle(color: Colors.white),
                                decoration: InputDecoration(
                                  hintText: S.tr(lang, 'chat_hint'),
                                  isDense: true,
                                ),
                                onSubmitted: (v) {
                                  if (v.trim().isEmpty) return;
                                  _inputCtrl.clear();
                                  _sendTurn('speech', transcript: v.trim());
                                },
                              ),
                            ),
                            const SizedBox(width: 8),
                            CactusPressable(
                              onTap: () {
                                final v = _inputCtrl.text.trim();
                                if (v.isEmpty) return;
                                _inputCtrl.clear();
                                _sendTurn('speech', transcript: v);
                              },
                              child: Container(
                                width: 46,
                                height: 46,
                                decoration: const BoxDecoration(
                                  color: CactusColors.lime,
                                  shape: BoxShape.circle,
                                ),
                                child: const Icon(
                                  LucideIcons.send,
                                  size: 18,
                                  color: Color(0xFF0E1109),
                                ),
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 10),
                        CactusButton(
                          label: S.tr(lang, 'block_scammer'),
                          icon: LucideIcons.phoneOff,
                          isDanger: true,
                          loading: _busy,
                          onPressed: () => _sendTurn('expose_scam'),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}

class _CallCircleBtn extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color bg;
  final Color fg;
  final bool loading;
  final VoidCallback onTap;

  const _CallCircleBtn({
    required this.icon,
    required this.label,
    required this.bg,
    required this.fg,
    this.loading = false,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        CactusPressable(
          onTap: loading ? null : onTap,
          child: Container(
            width: 72,
            height: 72,
            decoration: BoxDecoration(color: bg, shape: BoxShape.circle),
            alignment: Alignment.center,
            child: loading
                ? SizedBox(
                    width: 24,
                    height: 24,
                    child: CircularProgressIndicator(
                      strokeWidth: 2.5,
                      color: fg,
                    ),
                  )
                : Icon(icon, size: 28, color: fg),
          ),
        ),
        const SizedBox(height: 10),
        Text(
          label,
          style: const TextStyle(
            color: Colors.white70,
            fontSize: 13,
            fontWeight: FontWeight.w600,
          ),
        ),
      ],
    );
  }
}
