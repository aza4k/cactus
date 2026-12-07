import 'dart:convert';

import 'package:audioplayers/audioplayers.dart';
import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:image_picker/image_picker.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_mascot.dart';
import '../../core/widgets/cactus_widgets.dart';
import 'cactus_pet_screen.dart';

/// Messenger-style chat with the Cactus AI companion.
class PetChatScreen extends ConsumerStatefulWidget {
  const PetChatScreen({super.key});

  @override
  ConsumerState<PetChatScreen> createState() => _PetChatScreenState();
}

class _PetChatScreenState extends ConsumerState<PetChatScreen> {
  final _input = TextEditingController();
  final _scroll = ScrollController();
  final _player = AudioPlayer();

  List<Map<String, dynamic>> _messages = [];
  Map<String, dynamic> _state = const {};
  bool _loading = true;
  bool _sending = false;
  // True once the first streamed words arrived: the reply bubble replaces the typing dots.
  bool _streaming = false;
  String _mode = 'chat'; // chat | check
  bool _voice = false;

  List<String> get _abilities => ((_state['abilities'] as List?) ?? const [])
      .map((e) => e.toString())
      .toList();
  int get _level => (_state['level'] as num?)?.toInt() ?? 0;
  int get _used => (_state['used_today'] as num?)?.toInt() ?? 0;
  int get _limit => (_state['daily_limit'] as num?)?.toInt() ?? 0;
  int get _energy => (_state['energy'] as num?)?.toInt() ?? 0;
  int get _energyMax => (_state['energy_max'] as num?)?.toInt() ?? 0;
  int _costFor(String mode) {
    final costs = _state['energy_costs'];
    if (costs is! Map) return 0;
    var c = (costs[mode] as num?)?.toInt() ?? 0;
    if (_voice) c += (costs['voice_extra'] as num?)?.toInt() ?? 0;
    return c;
  }

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _input.dispose();
    _scroll.dispose();
    _player.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final data = await ref
          .read(companionRepositoryProvider)
          .fetchState(ref.read(localeProvider));
      if (!mounted) return;
      setState(() {
        _state = data;
        _messages = ((data['messages'] as List?) ?? const [])
            .whereType<Map>()
            .map((e) => Map<String, dynamic>.from(e))
            .toList();
        _loading = false;
      });
      _toBottom();
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _toBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scroll.hasClients) {
        _scroll.animateTo(
          _scroll.position.maxScrollExtent,
          duration: const Duration(milliseconds: 250),
          curve: Curves.easeOut,
        );
      }
    });
  }

  void _toast(String key) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(S.tr(ref.read(localeProvider), key))),
    );
  }

  Future<void> _send({
    String? text,
    String? mode,
    String? imageBase64,
    String? imageMime,
  }) async {
    final lang = ref.read(localeProvider);
    final body = (text ?? _input.text).trim();
    final sendMode = mode ?? _mode;
    if (_sending || (body.isEmpty && imageBase64 == null)) return;
    if (_used >= _limit) {
      _toast('pet_limit_reached');
      return;
    }
    final sendCostMode = imageBase64 != null ? 'image' : sendMode;
    if (_energyMax > 0 && _energy < _costFor(sendCostMode)) {
      _toast('pet_no_energy');
      return;
    }

    setState(() {
      _sending = true;
      _messages.add({
        'role': 'user',
        'mode': sendMode,
        'text': imageBase64 != null ? (body.isEmpty ? '📷' : body) : body,
        '_pending': true,
      });
      if (text == null) _input.clear();
    });
    _toBottom();

    try {
      final Map<String, dynamic> res;
      if (imageBase64 == null && sendMode == 'chat') {
        res = await _receiveStream(lang, body);
      } else {
        res = await ref
          .read(companionRepositoryProvider)
          .send(
            lang: lang,
            mode: sendMode,
            text: body,
            imageBase64: imageBase64,
            imageMime: imageMime,
            voice: _voice,
          );
      }
      if (!mounted) return;
      setState(() {
        if (_streaming) _messages.removeLast(); // the live reply bubble
        _streaming = false;
        _messages.removeLast();
        _messages.add(Map<String, dynamic>.from(res['user_message'] as Map));
        _messages.add(Map<String, dynamic>.from(res['message'] as Map));
        _state = {
          ..._state,
          'used_today': res['used_today'],
          'daily_limit': res['daily_limit'],
          'energy': res['energy'],
          'energy_max': res['energy_max'],
          'energy_costs': res['energy_costs'] ?? _state['energy_costs'],
        };
      });
      _toBottom();
      final audio = res['audio_url']?.toString();
      if (audio != null &&
          audio.isNotEmpty &&
          ref.read(preferencesProvider).soundEnabled) {
        final base = ref.read(apiClientProvider).baseUrl;
        try {
          await _player.play(
            UrlSource(audio.startsWith('http') ? audio : '$base$audio'),
          );
        } catch (_) {}
      }
    } on DioException catch (e) {
      if (!mounted) return;
      setState(_dropPending);
      final code = e.response?.statusCode;
      _toast(
        code == 429
            ? 'pet_limit_reached'
            : code == 409
            ? 'pet_no_energy'
            : 'pet_send_error',
      );
      if (code == 403 || code == 409) _load();
    } catch (_) {
      if (!mounted) return;
      setState(_dropPending);
      _toast('pet_send_error');
    } finally {
      if (mounted) setState(() => _sending = false);
    }
  }

  /// Removes the optimistic user message (and a half-streamed reply) after a failed send.
  void _dropPending() {
    if (_streaming && _messages.isNotEmpty) _messages.removeLast();
    _streaming = false;
    if (_messages.isNotEmpty) _messages.removeLast();
  }

  /// Shows the pet's reply word by word and returns the final "done" payload.
  Future<Map<String, dynamic>> _receiveStream(String lang, String body) async {
    final buffer = StringBuffer();
    await for (final ev in ref
        .read(companionRepositoryProvider)
        .sendStream(lang: lang, text: body, voice: _voice)) {
      if (!mounted) break;
      if (ev['type'] == 'delta') {
        buffer.write(ev['text'] ?? '');
        setState(() {
          if (!_streaming) {
            _streaming = true;
            _messages.add({'role': 'pet', 'mode': 'chat', 'text': ''});
          }
          _messages.last = {..._messages.last, 'text': buffer.toString()};
        });
        _toBottom();
      } else if (ev['type'] == 'done' || ev['message'] is Map) {
        // "done" event, or an older server that answered with one plain JSON reply.
        return ev;
      }
    }
    throw StateError('stream ended without a reply');
  }

  Future<void> _pickScreenshot() async {
    try {
      final file = await ImagePicker().pickImage(
        source: ImageSource.gallery,
        maxWidth: 1600,
        maxHeight: 1600,
        imageQuality: 80,
      );
      if (file == null) return;
      final bytes = await file.readAsBytes();
      final name = file.name.toLowerCase();
      final mime =
          file.mimeType ??
          (name.endsWith('.png')
              ? 'image/png'
              : (name.endsWith('.webp') ? 'image/webp' : 'image/jpeg'));
      await _send(
        text: _input.text,
        mode: 'image',
        imageBase64: base64Encode(bytes),
        imageMime: mime,
      );
      _input.clear();
    } catch (_) {
      _toast('pet_send_error');
    }
  }

  Future<void> _clear() async {
    await ref.read(companionRepositoryProvider).clear();
    if (mounted) setState(() => _messages = []);
  }

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);
    final pal = CactusPalette.of(context);
    final outfit = ref.watch(cactusCompanionProvider).equippedOutfit;

    return Scaffold(
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 640),
            child: Column(
              children: [
                // Header
                Padding(
                  padding: const EdgeInsets.fromLTRB(14, 10, 14, 10),
                  child: Row(
                    children: [
                      CactusCircleButton(
                        icon: LucideIcons.arrowLeft,
                        onTap: () => Navigator.of(context).maybePop(),
                      ),
                      const SizedBox(width: 10),
                      Container(
                        width: 44,
                        height: 44,
                        decoration: BoxDecoration(
                          color: pal.surface2,
                          shape: BoxShape.circle,
                        ),
                        child: CactusMascot(
                          mood: petMoodFor(outfit),
                          size: 40,
                          interactiveBounce: false,
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              S.tr(lang, 'nav_pet'),
                              style: const TextStyle(
                                fontSize: 16,
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                            Text(
                              _sending
                                  ? S.tr(lang, 'pet_typing')
                                  : '${S.tr(lang, 'pet_lvl_short')} $_level',
                              style: TextStyle(
                                fontSize: 12.5,
                                color: _sending
                                    ? pal.accentInk
                                    : pal.inkSecondary,
                              ),
                            ),
                          ],
                        ),
                      ),
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 10,
                          vertical: 5,
                        ),
                        decoration: BoxDecoration(
                          color: pal.surface2,
                          borderRadius: BorderRadius.circular(999),
                        ),
                        child: Tooltip(
                          message: S.tr(lang, 'pet_energy_hint'),
                          child: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              Icon(
                                LucideIcons.zap,
                                size: 13,
                                color: _energy < _costFor(_mode)
                                    ? CactusColors.danger
                                    : CactusColors.lime,
                              ),
                              const SizedBox(width: 4),
                              Text(
                                '$_energy/$_energyMax',
                                style: TextStyle(
                                  fontSize: 12,
                                  fontWeight: FontWeight.w700,
                                  color: pal.inkSecondary,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                      PopupMenuButton<String>(
                        icon: Icon(
                          LucideIcons.ellipsisVertical,
                          size: 20,
                          color: pal.inkSecondary,
                        ),
                        color: pal.surface2,
                        onSelected: (v) {
                          if (v == 'clear') _clear();
                        },
                        itemBuilder: (_) => [
                          PopupMenuItem(
                            value: 'clear',
                            child: Text(S.tr(lang, 'pet_clear')),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
                Divider(height: 1, color: pal.border),

                // Messages
                Expanded(
                  child: _loading
                      ? const Center(
                          child: CircularProgressIndicator(
                            color: CactusColors.lime,
                          ),
                        )
                      : (_messages.isEmpty
                            ? _EmptyState(
                                lang: lang,
                                coach: _abilities.contains('coach'),
                                onPick: (t) => _send(text: t, mode: 'chat'),
                              )
                            : ListView.builder(
                                controller: _scroll,
                                padding: const EdgeInsets.fromLTRB(
                                  14,
                                  14,
                                  14,
                                  8,
                                ),
                                itemCount:
                                    _messages.length +
                                    (_sending && !_streaming ? 1 : 0),
                                itemBuilder: (_, i) {
                                  if (i == _messages.length) {
                                    return const _TypingBubble();
                                  }
                                  return _MessageBubble(
                                    msg: _messages[i],
                                    lang: lang,
                                  );
                                },
                              )),
                ),

                // Composer
                Container(
                  padding: const EdgeInsets.fromLTRB(12, 8, 12, 12),
                  decoration: BoxDecoration(
                    border: Border(top: BorderSide(color: pal.border)),
                  ),
                  child: Column(
                    children: [
                      if (_abilities.contains('check') ||
                          _abilities.contains('voice'))
                        Padding(
                          padding: const EdgeInsets.only(bottom: 8),
                          child: Row(
                            children: [
                              CactusPillChip(
                                label: S.tr(lang, 'pet_mode_chat'),
                                selected: _mode == 'chat',
                                onTap: () => setState(() => _mode = 'chat'),
                              ),
                              const SizedBox(width: 8),
                              if (_abilities.contains('check'))
                                CactusPillChip(
                                  label: S.tr(lang, 'pet_mode_check'),
                                  selected: _mode == 'check',
                                  onTap: () => setState(() => _mode = 'check'),
                                ),
                              const Spacer(),
                              if (_abilities.contains('voice'))
                                Tooltip(
                                  message: S.tr(lang, 'pet_voice'),
                                  child: CactusCircleButton(
                                    icon: _voice
                                        ? LucideIcons.volume2
                                        : LucideIcons.volumeX,
                                    size: 38,
                                    iconColor: _voice
                                        ? CactusColors.lime
                                        : pal.inkMuted,
                                    onTap: () =>
                                        setState(() => _voice = !_voice),
                                  ),
                                ),
                            ],
                          ),
                        ),
                      Row(
                        crossAxisAlignment: CrossAxisAlignment.end,
                        children: [
                          if (_abilities.contains('image')) ...[
                            CactusCircleButton(
                              icon: LucideIcons.imagePlus,
                              onTap: _sending ? null : _pickScreenshot,
                            ),
                            const SizedBox(width: 8),
                          ],
                          Expanded(
                            child: TextField(
                              controller: _input,
                              minLines: 1,
                              maxLines: _mode == 'check' ? 6 : 4,
                              maxLength: 2000,
                              textInputAction: TextInputAction.send,
                              onSubmitted: (_) => _send(),
                              decoration: InputDecoration(
                                counterText: '',
                                hintText: S.tr(
                                  lang,
                                  _mode == 'check'
                                      ? 'pet_check_hint'
                                      : 'pet_chat_hint',
                                ),
                                filled: true,
                                fillColor: pal.surface1,
                                contentPadding: const EdgeInsets.symmetric(
                                  horizontal: 16,
                                  vertical: 12,
                                ),
                                border: OutlineInputBorder(
                                  borderRadius: BorderRadius.circular(22),
                                  borderSide: BorderSide.none,
                                ),
                              ),
                            ),
                          ),
                          const SizedBox(width: 8),
                          GestureDetector(
                            onTap: _sending ? null : () => _send(),
                            child: Container(
                              width: 46,
                              height: 46,
                              decoration: BoxDecoration(
                                color: _sending
                                    ? pal.surface2
                                    : CactusColors.lime,
                                shape: BoxShape.circle,
                              ),
                              child: Icon(
                                LucideIcons.arrowUp,
                                size: 20,
                                color: _sending
                                    ? pal.inkMuted
                                    : const Color(0xFF10171A),
                              ),
                            ),
                          ),
                        ],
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
}

class _EmptyState extends StatelessWidget {
  final String lang;
  final bool coach;
  final ValueChanged<String> onPick;

  const _EmptyState({
    required this.lang,
    required this.coach,
    required this.onPick,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final prompts = [
      S.tr(lang, 'pet_suggest_1'),
      S.tr(lang, 'pet_suggest_2'),
      S.tr(lang, 'pet_suggest_3'),
      if (coach) S.tr(lang, 'pet_suggest_coach'),
    ];
    return ListView(
      padding: const EdgeInsets.fromLTRB(20, 24, 20, 12),
      children: [
        const Center(child: CactusMascot(mood: CactusMood.wave, size: 110)),
        const SizedBox(height: 10),
        Text(
          S.tr(lang, 'pet_empty_title'),
          textAlign: TextAlign.center,
          style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
        ),
        const SizedBox(height: 18),
        for (final p in prompts)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: CactusPressable(
              onTap: () => onPick(p),
              child: Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 16,
                  vertical: 13,
                ),
                decoration: BoxDecoration(
                  color: pal.surface1,
                  borderRadius: BorderRadius.circular(18),
                ),
                child: Row(
                  children: [
                    Expanded(
                      child: Text(
                        p,
                        style: const TextStyle(fontSize: 14, height: 1.3),
                      ),
                    ),
                    Icon(
                      LucideIcons.arrowUpRight,
                      size: 16,
                      color: pal.inkMuted,
                    ),
                  ],
                ),
              ),
            ),
          ),
      ],
    );
  }
}

class _MessageBubble extends StatelessWidget {
  final Map<String, dynamic> msg;
  final String lang;

  const _MessageBubble({required this.msg, required this.lang});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final mine = msg['role'] == 'user';
    final analysis = msg['analysis'] is Map
        ? Map<String, dynamic>.from(msg['analysis'] as Map)
        : null;
    final mode = msg['mode']?.toString() ?? 'chat';
    final maxW = MediaQuery.of(context).size.width.clamp(0, 640) * 0.8;

    Widget content;
    if (!mine && analysis != null) {
      content = _VerdictCard(analysis: analysis, lang: lang);
    } else {
      content = Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          if (mine && mode != 'chat')
            Padding(
              padding: const EdgeInsets.only(bottom: 4),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(
                    mode == 'image'
                        ? LucideIcons.image
                        : LucideIcons.scanSearch,
                    size: 13,
                    color: const Color(0xFF10171A),
                  ),
                  const SizedBox(width: 5),
                  Text(
                    S.tr(
                      lang,
                      mode == 'image' ? 'pet_screenshot' : 'pet_mode_check',
                    ),
                    style: const TextStyle(
                      fontSize: 11.5,
                      fontWeight: FontWeight.w700,
                      color: Color(0xFF10171A),
                    ),
                  ),
                ],
              ),
            ),
          if ((msg['text'] ?? '').toString().isNotEmpty && msg['text'] != '📷')
            SelectableText(
              msg['text'].toString(),
              style: TextStyle(
                fontSize: 14.5,
                height: 1.4,
                color: mine ? const Color(0xFF10171A) : pal.inkPrimary,
              ),
            ),
        ],
      );
    }

    return Align(
      alignment: mine ? Alignment.centerRight : Alignment.centerLeft,
      child: Opacity(
        opacity: msg['_pending'] == true ? 0.7 : 1,
        child: Container(
          margin: const EdgeInsets.only(bottom: 8),
          constraints: BoxConstraints(maxWidth: maxW.toDouble()),
          padding: analysis != null && !mine
              ? EdgeInsets.zero
              : const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
          decoration: BoxDecoration(
            color: mine ? CactusColors.lime : pal.surface1,
            borderRadius: BorderRadius.only(
              topLeft: const Radius.circular(20),
              topRight: const Radius.circular(20),
              bottomLeft: Radius.circular(mine ? 20 : 6),
              bottomRight: Radius.circular(mine ? 6 : 20),
            ),
          ),
          child: content,
        ),
      ),
    );
  }
}

class _VerdictCard extends StatelessWidget {
  final Map<String, dynamic> analysis;
  final String lang;

  const _VerdictCard({required this.analysis, required this.lang});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final verdict = analysis['verdict']?.toString() ?? 'suspicious';
    final (color, icon) = switch (verdict) {
      'scam' => (const Color(0xFFFF5A5F), LucideIcons.shieldAlert),
      'safe' => (CactusColors.lime, LucideIcons.shieldCheck),
      _ => (const Color(0xFFFFB020), LucideIcons.triangleAlert),
    };
    final flags = ((analysis['red_flags'] as List?) ?? const [])
        .map((e) => e.toString())
        .toList();

    return Padding(
      padding: const EdgeInsets.all(14),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
            decoration: BoxDecoration(
              color: color.withValues(alpha: 0.16),
              borderRadius: BorderRadius.circular(999),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(icon, size: 15, color: color),
                const SizedBox(width: 6),
                Text(
                  S.tr(lang, 'pet_verdict_$verdict'),
                  style: TextStyle(
                    fontSize: 13,
                    fontWeight: FontWeight.w800,
                    color: color,
                  ),
                ),
              ],
            ),
          ),
          if (flags.isNotEmpty) ...[
            const SizedBox(height: 10),
            for (final f in flags)
              Padding(
                padding: const EdgeInsets.only(bottom: 6),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Padding(
                      padding: const EdgeInsets.only(top: 6),
                      child: Container(
                        width: 6,
                        height: 6,
                        decoration: BoxDecoration(
                          color: color,
                          shape: BoxShape.circle,
                        ),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        f,
                        style: const TextStyle(fontSize: 14, height: 1.35),
                      ),
                    ),
                  ],
                ),
              ),
          ],
          if ((analysis['advice'] ?? '').toString().isNotEmpty) ...[
            const SizedBox(height: 6),
            Text(
              analysis['advice'].toString(),
              style: TextStyle(
                fontSize: 13.5,
                height: 1.4,
                color: pal.inkSecondary,
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class _TypingBubble extends StatelessWidget {
  const _TypingBubble();

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Align(
      alignment: Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.only(bottom: 8),
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
        decoration: BoxDecoration(
          color: pal.surface1,
          borderRadius: BorderRadius.circular(20),
        ),
        child: SizedBox(
          width: 34,
          height: 10,
          child: LinearProgressIndicator(
            backgroundColor: pal.surface2,
            color: CactusColors.lime,
            borderRadius: BorderRadius.circular(99),
          ),
        ),
      ),
    );
  }
}
