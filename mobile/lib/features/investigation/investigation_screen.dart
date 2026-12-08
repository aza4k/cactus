import 'dart:async';
import 'package:audioplayers/audioplayers.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../../core/audio/bundled_voice.dart';
import '../../core/audio/sound_fx.dart';
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_mascot.dart';
import '../../core/widgets/cactus_vectors.dart';
import '../../core/widgets/cactus_widgets.dart';
import '../../core/widgets/duo_widgets.dart';
import 'perk_widgets.dart';

/// Chat bubble colours shared by every channel (messenger look).
class _ChatColors {
  static Color incoming(CactusPalette pal) => pal.surface2;
  static Color outgoing(CactusPalette pal) =>
      pal.isDark ? const Color(0xFF2F4320) : const Color(0xFFE2F5C6);
  static Color link(CactusPalette pal) =>
      pal.isDark ? const Color(0xFF6CC4F5) : const Color(0xFF0B7BC0);
}

class InvestigationScreen extends ConsumerStatefulWidget {
  final String? channel;
  final String? templateId;
  final bool isDaily;
  final String? replaySessionId;

  const InvestigationScreen({
    super.key,
    this.channel,
    this.templateId,
    this.isDaily = false,
    this.replaySessionId,
  });

  @override
  ConsumerState<InvestigationScreen> createState() =>
      _InvestigationScreenState();
}

class _InvestigationScreenState extends ConsumerState<InvestigationScreen> {
  Map<String, dynamic>? _session;
  Map<String, dynamic>? _result;
  bool _loading = true;
  bool _busy = false;
  String? _error;
  String? _selectedVerdict; // 'real_employee' | 'fraudster'
  String? _selectedTactic; // required when verdict == 'fraudster'

  Timer? _timer;
  int _elapsedSeconds = 0;

  // perk runtime state
  int _pressureElapsed = 0;
  int _freezeRemaining = 0;
  bool _breathPaused = false;
  String? _sixthSenseWord;

  String? _inlineHint;

  final ScrollController _scroll = ScrollController();

  Map<String, dynamic> get _perkSignals =>
      Map<String, dynamic>.from((_session?['perk_signals'] as Map?) ?? {});

  final AudioPlayer _audioPlayer = AudioPlayer();
  bool _playingAudio = false;
  String? _lastPlayedUrl;

  @override
  void initState() {
    super.initState();
    _audioPlayer.onPlayerStateChanged.listen((s) {
      if (mounted) setState(() => _playingAudio = s == PlayerState.playing);
    });
    BundledVoice.warmUp();
    _startNewSession();
  }

  @override
  void dispose() {
    _timer?.cancel();
    _scroll.dispose();
    _audioPlayer.dispose();
    super.dispose();
  }

  Future<void> _startNewSession() async {
    _timer?.cancel();
    setState(() {
      _loading = true;
      _result = null;
      _error = null;
      _selectedVerdict = null;
      _selectedTactic = null;
      _elapsedSeconds = 0;
      _pressureElapsed = 0;
      _freezeRemaining = 0;
      _breathPaused = false;
      _sixthSenseWord = null;
      _inlineHint = null;
    });

    final lang = ref.read(localeProvider);
    try {
      final sess = await ref.read(gameRepositoryProvider).startSession(
            lang: lang,
            channel: widget.channel,
            templateId: widget.templateId,
            isDaily: widget.isDaily,
            replaySessionId: widget.replaySessionId,
          );
      if (!mounted) return;
      setState(() {
        _session = sess;
        _loading = false;
      });
      _startClock();
      _maybePlayCallAudio(sess);
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _error = S.tr(lang, 'err_network_clean');
      });
    }
  }

  void _startClock() {
    _timer = Timer.periodic(const Duration(seconds: 1), (_) {
      if (!mounted || _result != null) return;
      setState(() {
        _elapsedSeconds++;
        if (_freezeRemaining > 0) {
          _freezeRemaining--;
        } else if (!_breathPaused) {
          _pressureElapsed++;
        }
      });
    });
  }

  void _scrollToEnd() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!_scroll.hasClients) return;
      _scroll.animateTo(
        _scroll.position.maxScrollExtent,
        duration: const Duration(milliseconds: 260),
        curve: Curves.easeOut,
      );
    });
  }

  Future<void> _usePerk(String perkCode) =>
      _sendAction({'action_type': 'perk', 'perk_code': perkCode});

  Future<void> _handleExtra(Map<String, dynamic> extra) async {
    final lang = ref.read(localeProvider);
    final word = extra['sixth_sense_word']?.toString();
    if (word != null && word.isNotEmpty) {
      setState(() => _sixthSenseWord = word);
    }
    final freeze = (extra['eagle_eye_freeze_seconds'] as num?)?.toInt() ?? 0;
    if (freeze > 0) setState(() => _freezeRemaining = freeze);
    if (extra['quick_verify_instant'] == true) {
      final out = (extra['tool_output'] ?? '').toString();
      if (out.isNotEmpty) setState(() => _inlineHint = out);
    }
    if (extra['trigger_take_a_breath_pause'] == true && mounted) {
      setState(() => _breathPaused = true);
      await showTakeABreathPause(context, lang);
      if (mounted) setState(() => _breathPaused = false);
    }
  }

  List<Map<String, dynamic>> _tacticOptions({required bool includeLegit}) =>
      List<Map<String, dynamic>>.from(
        ((_session?['tactic_options'] as List?) ?? [])
            .whereType<Map>()
            .map((e) => Map<String, dynamic>.from(e)),
      ).where((t) => includeLegit || t['code'] != 'legitimate_protocol').toList();

  String? _tacticLabel(String? code) {
    if (code == null || code.isEmpty) return null;
    return _tacticOptions(includeLegit: true)
        .where((t) => t['code'] == code)
        .map((t) => t['label'].toString())
        .firstOrNull;
  }

  Future<void> _maybePlayCallAudio(
    Map<String, dynamic> sess, {
    bool force = false,
  }) async {
    if (!force && !ref.read(preferencesProvider).soundEnabled) return;
    final relUrl = sess['latest_audio_url']?.toString();
    if (relUrl == null || relUrl.isEmpty) return;
    if (!force && _lastPlayedUrl == relUrl) return;
    _lastPlayedUrl = relUrl;
    try {
      if (_playingAudio) {
        try {
          await _audioPlayer.stop();
        } catch (_) {}
      }
      // Phone-call lines ship with the app: play the recording at once, no download.
      final asset = await BundledVoice.assetFor(relUrl);
      if (asset != null) {
        await _audioPlayer.play(AssetSource(asset));
        return;
      }
      final api = ref.read(apiClientProvider);
      final fullUrl =
          relUrl.startsWith('http') ? relUrl : '${api.baseUrl}$relUrl';
      await _audioPlayer.play(UrlSource(fullUrl));
    } catch (_) {}
  }

  String get _sessionId => (_session?['session_id'] ?? '').toString();

  Future<void> _sendAction(Map<String, dynamic> payload) async {
    if (_busy || _session == null) return;
    setState(() {
      _busy = true;
      _inlineHint = null;
    });
    final lang = ref.read(localeProvider);
    try {
      final res = await ref.read(gameRepositoryProvider).sendAction(
            sessionId: _sessionId,
            lang: lang,
            payload: payload,
          );
      if (!mounted) return;
      setState(() => _session = res.session);
      _scrollToEnd();
      _maybePlayCallAudio(res.session);
      if (res.extra.isNotEmpty) await _handleExtra(res.extra);
    } catch (_) {
      if (mounted) setState(() => _inlineHint = S.tr(lang, 'err_network_clean'));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  // Sheets─────────────────────────────────────────────────────────────

  Future<T?> _sheet<T>(Widget Function(BuildContext ctx, StateSetter setModal) body) {
    return showModalBottomSheet<T>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => StatefulBuilder(
        builder: (ctx, setModal) {
          final pal = CactusPalette.of(ctx);
          return ConstrainedBox(
            constraints: BoxConstraints(
              maxHeight: MediaQuery.of(ctx).size.height * 0.8,
            ),
            child: Container(
              padding: const EdgeInsets.fromLTRB(20, 12, 20, 20),
              decoration: BoxDecoration(
                color: pal.surface1,
                borderRadius:
                    const BorderRadius.vertical(top: Radius.circular(24)),
                border: Border.all(color: pal.border),
              ),
              child: SafeArea(
                top: false,
                child: SingleChildScrollView(
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Center(
                        child: Container(
                          width: 40,
                          height: 4,
                          decoration: BoxDecoration(
                            color: pal.border,
                            borderRadius: BorderRadius.circular(99),
                          ),
                        ),
                      ),
                      const SizedBox(height: 16),
                      body(ctx, setModal),
                    ],
                  ),
                ),
              ),
            ),
          );
        },
      ),
    );
  }

  /// Verification tools (+ early tactic guess). Results also land in the chat.
  void _openVerifySheet() {
    _sheet<void>((ctx, setModal) {
      final lang = ref.watch(localeProvider);
      final pal = CactusPalette.of(ctx);
      final tools = List<Map<String, dynamic>>.from(
        ((_session?['verification_tools'] as List?) ?? [])
            .whereType<Map>()
            .map((e) => Map<String, dynamic>.from(e)),
      );
      final turns = (_session?['turns'] as List?) ?? const [];
      final canPredict = _session?['is_replay_practice'] != true &&
          turns.length <= 4 &&
          (_session?['early_predicted_tactic'] ?? '').toString().isEmpty &&
          _tacticOptions(includeLegit: false).isNotEmpty;

      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            S.tr(lang, 'inv_verify'),
            style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: 14),
          for (final vt in tools) ...[
            _SheetAction(
              icon: vt['used'] == true ? LucideIcons.circleCheck : LucideIcons.search,
              label: vt['label'].toString(),
              done: vt['used'] == true,
              detail: vt['used'] == true ? vt['output'].toString() : null,
              onTap: vt['used'] == true || _busy
                  ? null
                  : () async {
                      Navigator.pop(ctx);
                      await _sendAction({
                        'action_type': 'tool',
                        'tool_code': vt['code'],
                        if (_perkSignals['quick_verify_available'] == true)
                          'quick_verify': true,
                      });
                    },
            ),
            const SizedBox(height: 8),
          ],
          if (canPredict) ...[
            const SizedBox(height: 6),
            Divider(color: pal.border, height: 20),
            _SheetAction(
              icon: LucideIcons.brain,
              label: S.tr(lang, 'early_predict_label'),
              onTap: () {
                Navigator.pop(ctx);
                _openTacticSheet(
                  title: S.tr(lang, 'early_predict_label'),
                  onPick: (code) => _sendAction({
                    'action_type': 'predict_tactic',
                    'tactic_code': code,
                  }),
                );
              },
            ),
          ],
        ],
      );
    });
  }

  void _openHintsSheet() {
    _sheet<void>((ctx, _) {
      final lang = ref.watch(localeProvider);
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            S.tr(lang, 'inv_hints'),
            style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: 14),
          PerkSignalsPanel(lang: lang, signals: _perkSignals),
        ],
      );
    });
  }

  void _openTacticSheet({
    required String title,
    required ValueChanged<String> onPick,
    String? selected,
  }) {
    _sheet<void>((ctx, _) {
      final lang = ref.watch(localeProvider);
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            title,
            style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: 14),
          TacticPicker(
            lang: lang,
            options: _tacticOptions(includeLegit: false),
            selected: selected,
            onSelect: (code) {
              Navigator.pop(ctx);
              onPick(code);
            },
          ),
        ],
      );
    });
  }

  void _chooseScam() {
    SoundFx.play(ref, Sfx.tap, volume: 0.5);
    final lang = ref.read(localeProvider);
    setState(() => _selectedVerdict = 'fraudster');
    if (_tacticOptions(includeLegit: false).isEmpty) return;
    _openTacticSheet(
      title: S.tr(lang, 'tactic_pick_hint'),
      selected: _selectedTactic,
      onPick: (code) => setState(() => _selectedTactic = code),
    );
  }

  /// Stars no longer depend on red-flag tapping:
  /// 0 when wrong; 1 for the right call, +1 for naming the right tactic
  /// (automatic for a safe message), +1 for deciding within 90 s without timing out.
  int _computeStars({required bool correct, required Map<String, dynamic> data}) {
    if (!correct) return 0;
    var stars = 1;
    final tacticOk = _selectedVerdict == 'real_employee' ||
        data['tactic_correct'] == true ||
        _tacticOptions(includeLegit: false).isEmpty;
    if (tacticOk) stars++;
    if (data['pressure_timed_out'] != true && _elapsedSeconds <= 90) stars++;
    return stars;
  }

  Future<void> _submitDirectVerdict() async {
    final chosen = _selectedVerdict;
    if (chosen == null || _busy) return;

    setState(() => _busy = true);
    if (_playingAudio) {
      try {
        await _audioPlayer.stop();
      } catch (_) {}
    }

    final lang = ref.read(localeProvider);
    try {
      final tacticCode = chosen == 'real_employee'
          ? 'legitimate_protocol'
          : (_selectedTactic ?? '');
      final data = await ref.read(gameRepositoryProvider).submitVerdict(
            sessionId: _sessionId,
            verdict: chosen,
            tacticCode: tacticCode,
            durationSeconds: _elapsedSeconds,
            lang: lang,
          );
      if (data['user'] is Map) {
        ref
            .read(authProvider.notifier)
            .updateUserMap(Map<String, dynamic>.from(data['user'] as Map));
      }
      final correct = data['verdict_correct'] == true;
      if (correct) {
        SoundFx.play(ref, Sfx.correct);
      } else {
        SoundFx.play(ref, Sfx.wrong);
        ref.read(cactusCompanionProvider.notifier).loseHeart();
      }
      if (data['pet_energy'] is num && data['pet_energy_max'] is num) {
        ref
            .read(cactusCompanionProvider.notifier)
            .syncPetEnergy(
              (data['pet_energy'] as num).toInt(),
              (data['pet_energy_max'] as num).toInt(),
            );
      }
      final stars = _computeStars(correct: correct, data: data);
      data['stars'] = stars;
      data['chosen_verdict'] = chosen;
      data['chosen_tactic_label'] = _tacticLabel(_selectedTactic);
      data['expected_tactic_label'] =
          _tacticLabel(data['expected_tactic']?.toString());
      final tplId = widget.templateId;
      if (stars > 0 && tplId != null) {
        ref.read(cactusCompanionProvider.notifier).recordStars(tplId, stars);
      }
      final unlocked = (data['newly_unlocked_achievements'] as List?) ?? [];
      if (unlocked.isNotEmpty) {
        ref.read(unlockedTrophyQueueProvider.notifier).enqueueAll(unlocked);
      }
      if (mounted) setState(() => _result = data);
    } catch (_) {
      if (mounted) setState(() => _inlineHint = S.tr(lang, 'err_network_clean'));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  // Build──────────────────────────────────────────────────────────────

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);
    final pal = CactusPalette.of(context);
    final companion = ref.watch(cactusCompanionProvider);

    if (_loading) {
      return const Scaffold(
        body: Center(
          child: CircularProgressIndicator(color: CactusColors.lime),
        ),
      );
    }

    if (_error != null || _session == null) {
      return Scaffold(
        body: SafeArea(
          child: Center(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const CactusMascot(mood: CactusMood.warning, size: 115),
                  const SizedBox(height: 14),
                  Text(
                    _error ?? S.tr(lang, 'err_network_clean'),
                    textAlign: TextAlign.center,
                    style: TextStyle(color: pal.inkSecondary),
                  ),
                  const SizedBox(height: 18),
                  Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      DuoButton(
                        label: S.tr(lang, 'close'),
                        isPrimary: false,
                        compact: true,
                        onPressed: () => Navigator.pop(context),
                      ),
                      const SizedBox(width: 10),
                      DuoButton(
                        label: S.tr(lang, 'retry'),
                        icon: LucideIcons.refreshCw,
                        compact: true,
                        onPressed: _startNewSession,
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
        ),
      );
    }

    if (_result != null) {
      final streak =
          (ref.read(authProvider).stats['current_streak'] as num?)?.toInt() ??
              1;
      return _ResultView(
        result: _result!,
        lang: lang,
        streak: streak,
        onClose: () => Navigator.pop(context),
      );
    }

    final sess = _session!;
    final channel = (sess['channel'] ?? 'phishing').toString();
    final turns = List<Map<String, dynamic>>.from(
      ((sess['turns'] as List?) ?? [])
          .whereType<Map>()
          .map((e) => Map<String, dynamic>.from(e)),
    );
    // Suggested replies the player already sent are not offered again.
    final sent = turns.map((t) => (t['player_input'] ?? '').toString()).toSet();
    final choices = List<String>.from((sess['current_choices'] as List?) ?? const [])
        .where((c) => !sent.contains(c))
        .toList();
    final hasTools = ((sess['verification_tools'] as List?) ?? const []).isNotEmpty;
    final hintCount = _countHints(_perkSignals);
    final predicted = _tacticLabel(sess['early_predicted_tactic']?.toString());

    return Scaffold(
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 560),
            child: Column(
              children: [
                // Top bar: back · case title · hearts
                Padding(
                  padding: const EdgeInsets.fromLTRB(16, 10, 16, 10),
                  child: Row(
                    children: [
                      CactusCircleButton(
                        icon: LucideIcons.chevronLeft,
                        onTap: () => Navigator.pop(context),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          (sess['title'] ?? '').toString(),
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          textAlign: TextAlign.center,
                          style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Container(
                        height: 44,
                        padding: const EdgeInsets.symmetric(horizontal: 12),
                        decoration: BoxDecoration(
                          color: pal.surface2,
                          borderRadius: BorderRadius.circular(999),
                        ),
                        child: Row(
                          children: [
                            const Icon(Icons.favorite_rounded, size: 17, color: CactusColors.danger),
                            const SizedBox(width: 4),
                            Text(
                              '${companion.hearts}',
                              style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w700),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),

                if (sess['pressure_timer_enabled'] == true)
                  Padding(
                    padding: const EdgeInsets.fromLTRB(16, 10, 16, 0),
                    child: PressureTimerBar(
                      lang: lang,
                      limitSeconds: (((sess['effective_time_limit_seconds'] as num?)?.toInt() ?? 0) -
                              ((sess['pressure_drain_seconds_total'] as num?)?.toInt() ?? 0))
                          .clamp(0, 1 << 30),
                      pressureElapsed: _pressureElapsed,
                      frozen: _freezeRemaining > 0 || _breathPaused,
                    ),
                  ),

                // Conversation / artifact
                Expanded(
                  child: ListView(
                    controller: _scroll,
                    padding: const EdgeInsets.fromLTRB(14, 14, 14, 12),
                    children: [
                      _ScenarioView(
                        lang: lang,
                        channel: channel,
                        session: sess,
                        turns: turns,
                        playingAudio: _playingAudio,
                        onReplayAudio: () => _maybePlayCallAudio(sess, force: true),
                      ),
                      if (_busy) const _TypingBubble(),
                      if (_inlineHint != null) _SystemNote(text: _inlineHint!),
                      if (choices.isNotEmpty && !_busy) ...[
                        const SizedBox(height: 8),
                        for (final ch in choices)
                          _SuggestedReply(
                            text: ch,
                            onTap: () => _sendAction({
                              'action_type': 'choice',
                              'input_text': ch,
                            }),
                          ),
                      ],
                    ],
                  ),
                ),

                // Quick replies + tools (messenger style)
                if (hasTools || hintCount > 0 || predicted != null ||
                    _perkSignals['eagle_eye_available'] == true ||
                    _perkSignals['sixth_sense_available'] == true ||
                    _freezeRemaining > 0 || _sixthSenseWord != null)
                  SizedBox(
                    height: 44,
                    child: ListView(
                      scrollDirection: Axis.horizontal,
                      padding: const EdgeInsets.symmetric(horizontal: 14),
                      children: [
                        if (hasTools)
                          _Chip(
                            icon: LucideIcons.search,
                            label: S.tr(lang, 'inv_verify'),
                            onTap: _busy ? null : _openVerifySheet,
                          ),
                        if (hintCount > 0)
                          _Chip(
                            icon: LucideIcons.lightbulb,
                            label: '${S.tr(lang, 'inv_hints')} · $hintCount',
                            onTap: _openHintsSheet,
                          ),
                        if (_perkSignals['eagle_eye_available'] == true || _freezeRemaining > 0)
                          _Chip(
                            icon: LucideIcons.eye,
                            label: _freezeRemaining > 0
                                ? '${S.tr(lang, 'perk_eagle_active')} ${_freezeRemaining}s'
                                : S.tr(lang, 'eagle_eye'),
                            onTap: _busy || _freezeRemaining > 0
                                ? null
                                : () => _usePerk('eagle_eye'),
                          ),
                        if (_perkSignals['sixth_sense_available'] == true || _sixthSenseWord != null)
                          _Chip(
                            icon: LucideIcons.sparkles,
                            label: _sixthSenseWord != null
                                ? '${S.tr(lang, 'sixth_sense')}: $_sixthSenseWord'
                                : S.tr(lang, 'sixth_sense'),
                            onTap: _busy || _sixthSenseWord != null
                                ? null
                                : () => _usePerk('sixth_sense'),
                          ),
                        if (predicted != null)
                          _Chip(
                            icon: LucideIcons.brain,
                            label: '${S.tr(lang, 'predict_tactic_done')}: $predicted',
                            onTap: null,
                          ),
                      ],
                    ),
                  ),

                // Verdict bar
                Container(
                  padding: const EdgeInsets.fromLTRB(14, 12, 14, 14),
                  decoration: BoxDecoration(
                    color: pal.surface1,
                    borderRadius: const BorderRadius.vertical(top: Radius.circular(26)),
                  ),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(
                        S.tr(lang, 'inv_question'),
                        style: TextStyle(
                          fontSize: 13,
                          fontWeight: FontWeight.w500,
                          color: pal.inkSecondary,
                        ),
                      ),
                      const SizedBox(height: 10),
                      Row(
                        children: [
                          Expanded(
                            child: _VerdictOption(
                              label: S.tr(lang, 'choice_safe'),
                              icon: LucideIcons.shieldCheck,
                              color: pal.accentInk,
                              selected: _selectedVerdict == 'real_employee',
                              onTap: () {
                                SoundFx.play(ref, Sfx.tap, volume: 0.5);
                                setState(() => _selectedVerdict = 'real_employee');
                              },
                            ),
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: _VerdictOption(
                              label: S.tr(lang, 'choice_scam'),
                              sublabel: _selectedVerdict == 'fraudster'
                                  ? _tacticLabel(_selectedTactic)
                                  : null,
                              icon: LucideIcons.triangleAlert,
                              color: CactusColors.danger,
                              selected: _selectedVerdict == 'fraudster',
                              onTap: _chooseScam,
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      DuoButton(
                        label: S.tr(lang, 'check_verdict_btn'),
                        loading: _busy && _selectedVerdict != null,
                        onPressed: _selectedVerdict == null ||
                                (_selectedVerdict == 'fraudster' &&
                                    _selectedTactic == null &&
                                    _tacticOptions(includeLegit: false).isNotEmpty)
                            ? null
                            : _submitDirectVerdict,
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  int _countHints(Map<String, dynamic> s) {
    var n = 0;
    for (final k in ['gut_feeling', 'profiler_card', 'attention_sector']) {
      if ((s[k]?.toString() ?? '').isNotEmpty) n++;
    }
    for (final k in [
      'authority_audit_banner',
      'artificial_deadline_warning',
      'iron_mind_active',
      'pressure_proof_active',
    ]) {
      if (s[k] == true) n++;
    }
    if (((s['clue_count'] as num?) ?? 0) > 0) n++;
    return n;
  }
}

// Small building blocks─────────────────────────────────────────────────

class _Chip extends StatelessWidget {
  final IconData icon;
  final String label;
  final VoidCallback? onTap;

  const _Chip({required this.icon, required this.label, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Padding(
      padding: const EdgeInsets.only(right: 8, top: 4, bottom: 4),
      child: CactusPressable(
        onTap: onTap,
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 13),
          alignment: Alignment.center,
          decoration: BoxDecoration(
            color: pal.surface2,
            borderRadius: BorderRadius.circular(99),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(icon, size: 15, color: pal.accentInk),
              const SizedBox(width: 6),
              ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 260),
                child: Text(
                  label,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.w500, color: pal.inkPrimary),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

/// Messenger-style suggested reply: tap to send it as your message.
class _SuggestedReply extends StatelessWidget {
  final String text;
  final VoidCallback onTap;

  const _SuggestedReply({required this.text, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Align(
      alignment: Alignment.centerRight,
      child: Padding(
        padding: const EdgeInsets.only(bottom: 8, left: 48),
        child: CactusPressable(
          onTap: onTap,
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: pal.accentInk.withValues(alpha: 0.6), width: 1.3),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Flexible(
                  child: Text(
                    text,
                    style: TextStyle(fontSize: 14.5, height: 1.35, color: pal.inkPrimary),
                  ),
                ),
                const SizedBox(width: 8),
                Icon(LucideIcons.send, size: 15, color: pal.accentInk),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _SheetAction extends StatelessWidget {
  final IconData icon;
  final String label;
  final String? detail;
  final bool done;
  final VoidCallback? onTap;

  const _SheetAction({
    required this.icon,
    required this.label,
    this.detail,
    this.done = false,
    this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CactusPressable(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: pal.surface2,
          borderRadius: BorderRadius.circular(14),
        ),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, size: 18, color: done ? pal.accentInk : pal.inkSecondary),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    label,
                    style: const TextStyle(fontSize: 14.5, fontWeight: FontWeight.w600),
                  ),
                  if (detail != null && detail!.isNotEmpty) ...[
                    const SizedBox(height: 4),
                    Text(
                      detail!,
                      style: TextStyle(fontSize: 13.5, height: 1.4, color: pal.inkSecondary),
                    ),
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _VerdictOption extends StatelessWidget {
  final String label;
  final String? sublabel;
  final IconData icon;
  final Color color;
  final bool selected;
  final VoidCallback onTap;

  const _VerdictOption({
    required this.label,
    this.sublabel,
    required this.icon,
    required this.color,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CactusPressable(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 140),
        height: 54,
        padding: const EdgeInsets.symmetric(horizontal: 12),
        decoration: BoxDecoration(
          color: selected ? color.withValues(alpha: 0.14) : pal.surface2,
          borderRadius: BorderRadius.circular(999),
          border: Border.all(
            color: selected ? color : Colors.transparent,
            width: 1.6,
          ),
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(icon, size: 19, color: selected ? color : pal.inkSecondary),
            const SizedBox(width: 8),
            Flexible(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    label,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      fontSize: 15,
                      fontWeight: FontWeight.w700,
                      color: selected ? color : pal.inkPrimary,
                    ),
                  ),
                  if (sublabel != null)
                    Text(
                      sublabel!,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(fontSize: 11.5, color: pal.inkSecondary),
                    ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

// Messenger primitives───────────────────────────────────────────────────

class _Bubble extends StatelessWidget {
  final bool outgoing;
  final Widget child;
  final String? time;

  const _Bubble({required this.outgoing, required this.child, this.time});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    const r = Radius.circular(18);
    const tail = Radius.circular(5);
    return Align(
      alignment: outgoing ? Alignment.centerRight : Alignment.centerLeft,
      child: ConstrainedBox(
        constraints: BoxConstraints(
          maxWidth: MediaQuery.of(context).size.width.clamp(0, 560) * 0.8,
        ),
        child: Container(
          margin: const EdgeInsets.only(bottom: 6),
          padding: const EdgeInsets.fromLTRB(13, 9, 13, 7),
          decoration: BoxDecoration(
            color: outgoing ? _ChatColors.outgoing(pal) : _ChatColors.incoming(pal),
            borderRadius: BorderRadius.only(
              topLeft: r,
              topRight: r,
              bottomLeft: outgoing ? r : tail,
              bottomRight: outgoing ? tail : r,
            ),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.end,
            mainAxisSize: MainAxisSize.min,
            children: [
              Align(alignment: Alignment.centerLeft, child: child),
              if (time != null && time!.isNotEmpty) ...[
                const SizedBox(height: 2),
                Text(
                  time!,
                  style: TextStyle(fontSize: 10.5, color: pal.inkMuted),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}

class _BubbleText extends StatelessWidget {
  final String text;
  final bool highlightUrgency;

  const _BubbleText(this.text, {this.highlightUrgency = false});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return urgencyText(
      text,
      highlight: highlightUrgency,
      style: TextStyle(
        fontSize: 15,
        height: 1.42,
        fontWeight: FontWeight.w400,
        color: pal.inkPrimary,
      ),
    );
  }
}

/// Centered grey note inside the chat (tool results, line closed, errors).
class _SystemNote extends StatelessWidget {
  final String text;
  final String? title;
  final IconData icon;

  const _SystemNote({required this.text, this.title, this.icon = LucideIcons.info});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8, horizontal: 18),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 13, vertical: 10),
        decoration: BoxDecoration(
          color: pal.surface1,
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: pal.border),
        ),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, size: 16, color: pal.inkSecondary),
            const SizedBox(width: 9),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (title != null && title!.isNotEmpty)
                    Text(
                      title!,
                      style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600),
                    ),
                  Text(
                    text,
                    style: TextStyle(fontSize: 13.5, height: 1.4, color: pal.inkSecondary),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _TypingBubble extends StatelessWidget {
  const _TypingBubble();

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return _Bubble(
      outgoing: false,
      child: SizedBox(
        width: 34,
        height: 16,
        child: Row(
          mainAxisAlignment: MainAxisAlignment.spaceEvenly,
          children: List.generate(
            3,
            (_) => Container(
              width: 6,
              height: 6,
              decoration: BoxDecoration(color: pal.inkMuted, shape: BoxShape.circle),
            ),
          ),
        ),
      ),
    );
  }
}

/// Chat header (avatar + name + handle) used by messenger, SMS and calls.
class _ChatHeader extends StatelessWidget {
  final String name;
  final String subtitle;
  final Widget? trailing;

  const _ChatHeader({required this.name, required this.subtitle, this.trailing});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Padding(
      padding: const EdgeInsets.only(bottom: 14),
      child: Row(
        children: [
          CactusAgentAvatar(seed: name, label: name, size: 42),
          const SizedBox(width: 11),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  name,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
                ),
                if (subtitle.isNotEmpty)
                  Text(
                    subtitle,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(fontSize: 13, color: pal.inkSecondary),
                  ),
              ],
            ),
          ),
          ?trailing,
        ],
      ),
    );
  }
}

// Scenario renderer─────────────────────────────────────────────────────

class _ScenarioView extends StatelessWidget {
  final String lang;
  final String channel;
  final Map<String, dynamic> session;
  final List<Map<String, dynamic>> turns;
  final bool playingAudio;
  final VoidCallback onReplayAudio;

  const _ScenarioView({
    required this.lang,
    required this.channel,
    required this.session,
    required this.turns,
    required this.playingAudio,
    required this.onReplayAudio,
  });

  bool get _highlightUrgency =>
      (session['perk_signals'] as Map?)?['urgency_highlight_enabled'] == true;

  static bool _hasValue(Object? v) {
    if (v == null) return false;
    final s = v.toString().trim().toLowerCase();
    return s.isNotEmpty && s != "yo'q" && s != 'нет' && s != 'none' && s != '—';
  }

  static final _emailRe = RegExp(r'[\w.+-]+@[\w-]+\.[\w.]+');

  Map<String, dynamic> get _artifact =>
      Map<String, dynamic>.from((session['workspace_artifact'] as Map?) ?? {});

  @override
  Widget build(BuildContext context) {
    final children = <Widget>[];
    final a = _artifact;
    final name = (a['from_name'] ?? session['counterparty_name'] ?? '').toString();

    switch (channel) {
      case 'phishing':
        final from = (a['from_email'] ?? '').toString();
        final isEmail = _emailRe.hasMatch(from);
        if (isEmail) {
          children.add(_EmailCard(artifact: a, name: name, lang: lang, highlightUrgency: _highlightUrgency));
          children.add(const SizedBox(height: 14));
        } else {
          children.add(_ChatHeader(name: name, subtitle: from));
          if (_hasValue(a['subject'])) {
            children.add(_Bubble(outgoing: false, child: _BubbleText(a['subject'].toString(), highlightUrgency: _highlightUrgency)));
          }
          if (_hasValue(a['body'])) {
            children.add(_Bubble(outgoing: false, child: _BubbleText(a['body'].toString(), highlightUrgency: _highlightUrgency)));
          }
          final cta = (a['cta_label'] ?? '').toString();
          final url = (a['cta_url_preview'] ?? '').toString();
          if (cta.isNotEmpty || url.isNotEmpty) {
            children.add(_Bubble(outgoing: false, child: _LinkPreview(title: cta, url: url)));
          }
          if (_hasValue(a['attachment'])) {
            children.add(_Bubble(outgoing: false, child: _FileRow(name: a['attachment'].toString())));
          }
        }
      case 'phone_call':
        children.add(_ChatHeader(
          name: (session['counterparty_name'] ?? '').toString(),
          subtitle: (a['caller_display'] ?? '').toString(),
          trailing: _RoundIconButton(
            icon: playingAudio ? LucideIcons.volume2 : LucideIcons.play,
            onTap: onReplayAudio,
          ),
        ));
      case 'transaction':
        children.add(_TransferCard(artifact: a, lang: lang));
        children.add(const SizedBox(height: 14));
      default:
        children.add(_DocumentCard(artifact: a));
        children.add(const SizedBox(height: 14));
    }

    // Conversation thread (opening message, replies, tool checks).
    for (final t in turns) {
      final type = (t['action_type'] ?? '').toString();
      final reply = (t['counterparty_reply'] ?? '').toString();
      final input = (t['player_input'] ?? '').toString();
      final time = (t['timestamp'] ?? '').toString();
      if (type == 'tool') {
        children.add(_SystemNote(
          icon: LucideIcons.search,
          title: input.replaceAll(RegExp(r'^\[|\]$'), ''),
          text: reply,
        ));
        continue;
      }
      if (type != 'system' && input.isNotEmpty && !input.startsWith('[')) {
        children.add(_Bubble(outgoing: true, time: time, child: _BubbleText(input)));
      }
      if (reply.isEmpty) continue;
      if (type == 'ended') {
        children.add(_SystemNote(icon: LucideIcons.phoneOff, text: reply));
      } else {
        children.add(_Bubble(
          outgoing: false,
          time: time,
          child: _BubbleText(reply, highlightUrgency: _highlightUrgency),
        ));
      }
    }

    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: children);
  }
}

class _RoundIconButton extends StatelessWidget {
  final IconData icon;
  final VoidCallback onTap;

  const _RoundIconButton({required this.icon, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CactusPressable(
      onTap: onTap,
      child: Container(
        width: 40,
        height: 40,
        decoration: BoxDecoration(color: pal.surface2, shape: BoxShape.circle),
        child: Icon(icon, size: 18, color: pal.accentInk),
      ),
    );
  }
}

class _LinkPreview extends StatelessWidget {
  final String title;
  final String url;

  const _LinkPreview({required this.title, required this.url});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Container(
      padding: const EdgeInsets.only(left: 10),
      decoration: BoxDecoration(
        border: Border(left: BorderSide(color: _ChatColors.link(pal), width: 3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (title.isNotEmpty)
            Text(title, style: const TextStyle(fontSize: 14.5, fontWeight: FontWeight.w600)),
          if (url.isNotEmpty)
            Text(
              url,
              style: TextStyle(
                fontSize: 13.5,
                color: _ChatColors.link(pal),
                decoration: TextDecoration.underline,
                decorationColor: _ChatColors.link(pal),
              ),
            ),
        ],
      ),
    );
  }
}

class _FileRow extends StatelessWidget {
  final String name;

  const _FileRow({required this.name});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(
          width: 36,
          height: 36,
          decoration: BoxDecoration(
            color: pal.surface1,
            borderRadius: BorderRadius.circular(10),
          ),
          child: Icon(LucideIcons.fileText, size: 18, color: pal.inkSecondary),
        ),
        const SizedBox(width: 10),
        Flexible(
          child: Text(name, style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w500)),
        ),
      ],
    );
  }
}

/// A label/value row used by email, transfer and document cards.
class _Field extends StatelessWidget {
  final String label;
  final String value;
  final bool strong;

  const _Field(this.label, this.value, {this.strong = false});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 104,
            child: Text(label, style: TextStyle(fontSize: 13, color: pal.inkMuted)),
          ),
          Expanded(
            child: Text(
              value,
              style: TextStyle(
                fontSize: 14,
                fontWeight: strong ? FontWeight.w600 : FontWeight.w400,
                color: pal.inkPrimary,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _EmailCard extends StatelessWidget {
  final Map<String, dynamic> artifact;
  final String name;
  final String lang;
  final bool highlightUrgency;

  const _EmailCard({
    required this.artifact,
    required this.name,
    required this.lang,
    required this.highlightUrgency,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final a = artifact;
    final from = (a['from_email'] ?? '').toString();
    final replyTo = a['reply_to']?.toString();
    final cta = (a['cta_label'] ?? '').toString();
    final url = (a['cta_url_preview'] ?? '').toString();
    final attachment = (a['attachment'] ?? '').toString();

    return CactusCard(
      padding: const EdgeInsets.all(16),
      radius: 18,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              CactusAgentAvatar(seed: name, label: name, size: 38),
              const SizedBox(width: 10),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(name, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
                    Text(from, style: TextStyle(fontSize: 13, color: pal.inkSecondary)),
                  ],
                ),
              ),
            ],
          ),
          if (_ScenarioView._hasValue(replyTo) && replyTo != from) ...[
            const SizedBox(height: 6),
            _Field(S.tr(lang, 'mail_reply_to'), replyTo!),
          ],
          if (_ScenarioView._hasValue(a['subject'])) ...[
            const SizedBox(height: 12),
            Text(
              a['subject'].toString(),
              style: const TextStyle(fontSize: 16.5, fontWeight: FontWeight.w700, height: 1.3),
            ),
          ],
          const SizedBox(height: 8),
          urgencyText(
            (a['body'] ?? '').toString(),
            highlight: highlightUrgency,
            style: TextStyle(fontSize: 15, height: 1.5, color: pal.inkPrimary),
          ),
          if (cta.isNotEmpty || url.isNotEmpty) ...[
            const SizedBox(height: 14),
            _LinkPreview(title: cta, url: url),
          ],
          if (attachment.isNotEmpty) ...[
            const SizedBox(height: 12),
            _FileRow(name: attachment),
          ],
        ],
      ),
    );
  }
}

class _TransferCard extends StatelessWidget {
  final Map<String, dynamic> artifact;
  final String lang;

  const _TransferCard({required this.artifact, required this.lang});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final a = artifact;
    return CactusCard(
      padding: const EdgeInsets.all(18),
      radius: 18,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            (a['operation_type'] ?? '').toString(),
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 13, color: pal.inkSecondary),
          ),
          const SizedBox(height: 4),
          Text(
            (a['amount'] ?? '').toString(),
            textAlign: TextAlign.center,
            style: CactusTheme.mono(size: 26, weight: FontWeight.w700, color: pal.inkPrimary),
          ),
          const SizedBox(height: 12),
          Divider(color: pal.border, height: 1),
          const SizedBox(height: 6),
          if (_ScenarioView._hasValue(a['beneficiary_merchant']))
            _Field(S.tr(lang, 'bank_merchant'), a['beneficiary_merchant'].toString(), strong: true),
          if (_ScenarioView._hasValue(a['iban_or_card']))
            _Field(S.tr(lang, 'inv_account'), a['iban_or_card'].toString()),
          if (_ScenarioView._hasValue(a['gateway_domain']))
            _Field(S.tr(lang, 'inv_website'), a['gateway_domain'].toString()),
        ],
      ),
    );
  }
}

class _DocumentCard extends StatelessWidget {
  final Map<String, dynamic> artifact;

  const _DocumentCard({required this.artifact});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final a = artifact;
    return CactusCard(
      padding: const EdgeInsets.all(18),
      radius: 18,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            (a['doc_title'] ?? '').toString(),
            style: const TextStyle(fontSize: 16.5, fontWeight: FontWeight.w700, height: 1.3),
          ),
          if (_ScenarioView._hasValue(a['issuer']))
            Padding(
              padding: const EdgeInsets.only(top: 3),
              child: Text(a['issuer'].toString(), style: TextStyle(fontSize: 13, color: pal.inkSecondary)),
            ),
          if (_ScenarioView._hasValue(a['tin_stir'])) ...[
            const SizedBox(height: 8),
            Text(a['tin_stir'].toString(), style: CactusTheme.mono(size: 13, weight: FontWeight.w500, color: pal.inkSecondary)),
          ],
          const SizedBox(height: 12),
          Text(
            (a['doc_body'] ?? '').toString(),
            style: TextStyle(fontSize: 15, height: 1.5, color: pal.inkPrimary),
          ),
          if (_ScenarioView._hasValue(a['stamp_note'])) ...[
            const SizedBox(height: 12),
            Text(
              a['stamp_note'].toString(),
              style: TextStyle(fontSize: 13, fontStyle: FontStyle.italic, color: pal.inkSecondary),
            ),
          ],
          if (_ScenarioView._hasValue(a['attachment_name'])) ...[
            const SizedBox(height: 12),
            _FileRow(name: a['attachment_name'].toString()),
          ],
        ],
      ),
    );
  }
}

// Result────────────────────────────────────────────────────────────────

class _ResultView extends StatefulWidget {
  final Map<String, dynamic> result;
  final String lang;
  final int streak;
  final VoidCallback onClose;

  const _ResultView({
    required this.result,
    required this.lang,
    required this.streak,
    required this.onClose,
  });

  @override
  State<_ResultView> createState() => _ResultViewState();
}

class _ResultViewState extends State<_ResultView> {
  int _stage = 0;

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final result = widget.result;
    final lang = widget.lang;
    final won = result['verdict_correct'] == true;
    final isRepeat = result['is_repeat_practice'] == true;
    final showStreakToday = result['streak_extended_today'] == true;
    final stars = (result['stars'] as num?)?.toInt() ?? 0;
    final statContributions = List<Map<String, dynamic>>.from(
      ((result['stat_contributions'] as List?) ?? [])
          .whereType<Map>()
          .map((e) => Map<String, dynamic>.from(e)),
    );

    final isSafe = result['is_real_character'] == true ||
        result['expected_tactic'] == 'legitimate_protocol';
    final expectedLabel = isSafe
        ? S.tr(lang, 'choice_safe')
        : [
            S.tr(lang, 'choice_scam'),
            if ((result['expected_tactic_label'] ?? '').toString().isNotEmpty)
              result['expected_tactic_label'].toString(),
          ].join(' · ');

    // Once-per-day streak celebration
    if (_stage == 1) {
      return Scaffold(
        body: SafeArea(
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 460),
              child: Padding(
                padding: const EdgeInsets.fromLTRB(22, 24, 22, 22),
                child: Column(
                  children: [
                    const Spacer(),
                    const Icon(
                      Icons.local_fire_department_rounded,
                      size: 88,
                      color: Color(0xFFFF9600),
                    ),
                    Text(
                      '${widget.streak}',
                      style: const TextStyle(
                        fontSize: 56,
                        fontWeight: FontWeight.w800,
                        color: Color(0xFFFF9600),
                        height: 1.0,
                      ),
                    ),
                    const SizedBox(height: 6),
                    Text(
                      S.tr(lang, 'streak_days_row'),
                      style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w700),
                    ),
                    const SizedBox(height: 22),
                    WeeklyStreakStrip(lang: lang, currentStreak: widget.streak),
                    const Spacer(),
                    DuoButton(label: S.tr(lang, 'continue_btn'), onPressed: widget.onClose),
                  ],
                ),
              ),
            ),
          ),
        ),
      );
    }

    return Scaffold(
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 480),
            child: Column(
              children: [
                Expanded(
                  child: ListView(
                    padding: const EdgeInsets.fromLTRB(20, 28, 20, 20),
                    children: [
                      Center(
                        child: CactusMascot(
                          mood: won ? CactusMood.trophy : CactusMood.sad,
                          size: 120,
                        ),
                      ),
                      const SizedBox(height: 12),
                      Text(
                        won
                            ? S.tr(lang, 'lesson_complete_title')
                            : S.tr(lang, 'lesson_failed_title'),
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          fontSize: 24,
                          fontWeight: FontWeight.w800,
                          color: won ? pal.accentInk : CactusColors.danger,
                        ),
                      ),
                      if (won && stars > 0) ...[
                        const SizedBox(height: 12),
                        Center(child: DuoStars(earned: stars, size: 36, animate: true)),
                      ],
                      if (isRepeat) ...[
                        const SizedBox(height: 8),
                        Text(
                          S.tr(lang, 'repeat_practice_badge'),
                          textAlign: TextAlign.center,
                          style: TextStyle(fontSize: 13, color: pal.inkMuted),
                        ),
                      ],
                      const SizedBox(height: 20),

                      // What the right answer was
                      CactusCard(
                        padding: const EdgeInsets.all(16),
                        radius: 18,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              S.tr(lang, 'inv_correct_answer'),
                              style: TextStyle(fontSize: 12.5, color: pal.inkMuted),
                            ),
                            const SizedBox(height: 3),
                            Row(
                              children: [
                                Icon(
                                  isSafe ? LucideIcons.shieldCheck : LucideIcons.triangleAlert,
                                  size: 18,
                                  color: isSafe ? pal.accentInk : CactusColors.danger,
                                ),
                                const SizedBox(width: 8),
                                Expanded(
                                  child: Text(
                                    expectedLabel,
                                    style: const TextStyle(fontSize: 15.5, fontWeight: FontWeight.w700),
                                  ),
                                ),
                              ],
                            ),
                            if ((result['debrief_summary'] ?? '').toString().isNotEmpty) ...[
                              const SizedBox(height: 12),
                              Text(
                                result['debrief_summary'].toString(),
                                style: TextStyle(fontSize: 14.5, height: 1.5, color: pal.inkSecondary),
                              ),
                            ],
                          ],
                        ),
                      ),

                      if (result['pressure_timed_out'] == true ||
                          result['counterparty_gave_up'] == true) ...[
                        const SizedBox(height: 12),
                        Text(
                          result['pressure_timed_out'] == true
                              ? S.tr(lang, 'pressure_timeout_note')
                              : S.tr(lang, 'fraudster_gave_up_note'),
                          textAlign: TextAlign.center,
                          style: TextStyle(fontSize: 13, color: pal.inkSecondary),
                        ),
                      ],
                      if (!isRepeat && statContributions.isNotEmpty) ...[
                        const SizedBox(height: 14),
                        StatGrowthCard(lang: lang, contributions: statContributions),
                      ],
                      if (!isRepeat &&
                          result['show_missed_clue_locations'] == true &&
                          ((result['clues_all'] as List?) ?? []).isNotEmpty) ...[
                        const SizedBox(height: 14),
                        _ClueMapCard(
                          lang: lang,
                          clues: ((result['clues_all'] as List?) ?? [])
                              .whereType<Map>()
                              .map((e) => Map<String, dynamic>.from(e))
                              .toList(),
                        ),
                      ],
                      if (!isRepeat && result['pet_energy_gained'] is num) ...[
                        const SizedBox(height: 12),
                        _PetEnergyNote(
                          lang: lang,
                          gained: (result['pet_energy_gained'] as num).toInt(),
                          energy: (result['pet_energy'] as num?)?.toInt() ?? 0,
                          max: (result['pet_energy_max'] as num?)?.toInt() ?? 0,
                        ),
                      ],
                    ],
                  ),
                ),
                Container(
                  padding: const EdgeInsets.fromLTRB(20, 12, 20, 16),
                  decoration: BoxDecoration(
                    color: pal.surface1,
                    border: Border(top: BorderSide(color: pal.border)),
                  ),
                  child: DuoButton(
                    label: S.tr(lang, 'continue_btn'),
                    onPressed: () {
                      if (showStreakToday) {
                        setState(() => _stage = 1);
                      } else {
                        widget.onClose();
                      }
                    },
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}


/// Awareness Lv.20 perk: "you found 3 of 5 clues - here is where the other 2 were".
class _ClueMapCard extends StatelessWidget {
  final String lang;
  final List<Map<String, dynamic>> clues;
  const _ClueMapCard({required this.lang, required this.clues});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final found = clues.where((c) => c['spotted'] == true).length;
    const green = Color(0xFF22C55E); // Awareness colour (GDD)
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 12),
      decoration: BoxDecoration(
        color: pal.surface1,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: green.withValues(alpha: 0.35)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Icon(LucideIcons.scanSearch, size: 18, color: green),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  S.tr(lang, 'clue_map_title')
                      .replaceAll('{found}', '$found')
                      .replaceAll('{total}', '${clues.length}'),
                  style: const TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(99),
            child: LinearProgressIndicator(
              value: clues.isEmpty ? 0 : found / clues.length,
              minHeight: 6,
              backgroundColor: pal.surface2,
              color: green,
            ),
          ),
          const SizedBox(height: 10),
          for (final c in clues)
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Icon(
                    c['spotted'] == true
                        ? LucideIcons.circleCheck
                        : LucideIcons.circleDashed,
                    size: 16,
                    color: c['spotted'] == true ? green : pal.inkSecondary,
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text.rich(
                      TextSpan(
                        children: [
                          TextSpan(
                            text:
                                '${S.tr(lang, 'clue_zone_${c['zone'] ?? 'body'}')}'
                                '${c['subtle'] == true ? ' · ${S.tr(lang, 'clue_subtle')}' : ''}\n',
                            style: TextStyle(
                              fontSize: 11.5,
                              fontWeight: FontWeight.w700,
                              color: pal.inkSecondary,
                            ),
                          ),
                          TextSpan(
                            text: (c['text'] ?? '').toString(),
                            style: TextStyle(
                              fontSize: 13.5,
                              height: 1.35,
                              color: c['spotted'] == true
                                  ? null
                                  : pal.inkSecondary,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
            ),
        ],
      ),
    );
  }
}

class _PetEnergyNote extends StatelessWidget {
  final String lang;
  final int gained;
  final int energy;
  final int max;
  const _PetEnergyNote({
    required this.lang,
    required this.gained,
    required this.energy,
    required this.max,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
      decoration: BoxDecoration(
        color: pal.surface2,
        borderRadius: BorderRadius.circular(14),
      ),
      child: Row(
        children: [
          const Icon(LucideIcons.zap, size: 16, color: CactusColors.lime),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              S.tr(lang, 'pet_energy_gain')
                  .replaceAll('{gain}', '$gained')
                  .replaceAll('{energy}', '$energy')
                  .replaceAll('{max}', '$max'),
              style: TextStyle(fontSize: 13, color: pal.inkSecondary),
            ),
          ),
        ],
      ),
    );
  }
}
