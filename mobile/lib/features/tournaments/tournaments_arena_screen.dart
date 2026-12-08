import 'dart:async';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:web_socket_channel/web_socket_channel.dart';
import '../../core/audio/sound_fx.dart';
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_vectors.dart';
import '../../core/widgets/cactus_widgets.dart';
import '../voice_call/voice_vishing_screen.dart';

class TournamentsArenaScreen extends ConsumerStatefulWidget {
  const TournamentsArenaScreen({super.key});

  @override
  ConsumerState<TournamentsArenaScreen> createState() =>
      _TournamentsArenaScreenState();
}

class _TournamentsArenaScreenState
    extends ConsumerState<TournamentsArenaScreen> {
  Map<String, dynamic>? _lobby;
  Map<String, dynamic>? _myInspection;
  final _codeCtrl = TextEditingController();
  final _msgCtrl = TextEditingController();
  WebSocketChannel? _ws;
  StreamSubscription? _wsSub;
  String? _wsCode;
  Timer? _wsRetry;
  int _wsAttempts = 0;
  bool _busy = false;

  @override
  void dispose() {
    _disconnectWs();
    _codeCtrl.dispose();
    _msgCtrl.dispose();
    super.dispose();
  }

  void _disconnectWs() {
    _wsCode = null;
    _wsRetry?.cancel();
    _wsRetry = null;
    _closeSocket();
  }

  void _closeSocket() {
    _wsSub?.cancel();
    _wsSub = null;
    _ws?.sink.close();
    _ws = null;
  }

  Future<void> _connectWs(String code) async {
    _disconnectWs();
    _wsCode = code;
    _wsAttempts = 0;
    await _openSocket();
  }

  Future<void> _openSocket() async {
    final code = _wsCode;
    if (code == null || !mounted) return;
    _closeSocket();
    try {
      final api = ref.read(apiClientProvider);
      final token = await api.getAccessToken();
      if (_wsCode != code) return;
      final uri = Uri.parse(
        '${api.wsBaseUrl}/ws/tournaments/$code/${token != null ? '?token=$token' : ''}',
      );
      final ws = WebSocketChannel.connect(uri);
      _ws = ws;
      _wsSub = ws.stream.listen(
        (raw) async {
          _wsAttempts = 0;
          try {
            final decoded = jsonDecode(raw.toString());
            if (decoded is Map && decoded['lobby'] is Map) {
              await _refreshLobbyInLocale();
            }
          } catch (_) {}
        },
        onError: (_) {},
        onDone: () {
          // 4401/4403: the server refused this player; retrying will not help.
          final refused = ws.closeCode == 4401 || ws.closeCode == 4403;
          if (_ws == ws && !refused) _scheduleReconnect();
        },
        cancelOnError: true,
      );
      await ws.ready;
    } catch (_) {
      _scheduleReconnect();
    }
  }

  /// The connection dropped (weak signal, tunnel, Wi-Fi to mobile data): reconnect
  /// with a growing pause and fetch the room once, so no move is missed.
  void _scheduleReconnect() {
    if (_wsCode == null || !mounted || _wsRetry != null) return;
    if (_lobby?['status'] == 'completed') return;
    final seconds = [1, 2, 4, 8, 15][_wsAttempts.clamp(0, 4)];
    _wsAttempts++;
    _wsRetry = Timer(Duration(seconds: seconds), () async {
      _wsRetry = null;
      if (_wsCode == null || !mounted) return;
      await _refreshLobbyInLocale();
      await _openSocket();
    });
  }

  Future<void> _refreshLobbyInLocale() async {
    final code = _lobby?['code']?.toString();
    if (code == null || code.isEmpty) return;
    try {
      final lang = ref.read(localeProvider);
      final fresh = await ref
          .read(arenaRepositoryProvider)
          .fetchLobby(code: code, lang: lang);
      if (mounted) {
        setState(() => _lobby = fresh);
      }
    } catch (_) {}
  }

  void _showToast(String msg) {
    if (!mounted) return;
    ScaffoldMessenger.maybeOf(context)?.showSnackBar(
      SnackBar(
        content: Text(msg, style: const TextStyle(fontWeight: FontWeight.w700)),
        behavior: SnackBarBehavior.floating,
        duration: const Duration(seconds: 3),
      ),
    );
  }

  Future<void> _quickStartMafia() async {
    setState(() {
      _busy = true;
      _myInspection = null;
    });
    final lang = ref.read(localeProvider);
    try {
      final repo = ref.read(arenaRepositoryProvider);
      final created = await repo.createLobby(lang);
      final code = created['code'].toString();
      final started = await repo.startMatch(code: code, lang: lang);
      if (mounted) {
        setState(() => _lobby = started);
        _connectWs(code);
      }
    } catch (_) {
      _showToast(S.tr(lang, 'err_network_clean'));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _createRoom() async {
    setState(() {
      _busy = true;
      _myInspection = null;
    });
    final lang = ref.read(localeProvider);
    try {
      final lob = await ref.read(arenaRepositoryProvider).createLobby(lang);
      if (mounted) {
        setState(() => _lobby = lob);
        _connectWs(lob['code'].toString());
      }
    } catch (_) {
      _showToast(S.tr(lang, 'err_network_clean'));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _joinRoom(String code, {bool addBot = false}) async {
    final trimmed = code.trim();
    if (trimmed.isEmpty) return;
    setState(() => _busy = true);
    final lang = ref.read(localeProvider);
    try {
      final lob = await ref.read(arenaRepositoryProvider).joinLobby(
            code: trimmed,
            lang: lang,
            addBot: addBot,
          );
      if (mounted) {
        setState(() {
          _lobby = lob;
          if (!addBot) _myInspection = null;
        });
        _connectWs(lob['code'].toString());
      }
    } catch (_) {
      _showToast(S.tr(lang, 'err_network_clean'));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _startMatch() async {
    if (_lobby == null) return;
    setState(() {
      _busy = true;
      _myInspection = null;
    });
    final lang = ref.read(localeProvider);
    try {
      final lob = await ref.read(arenaRepositoryProvider).startMatch(
            code: _lobby!['code'].toString(),
            lang: lang,
          );
      if (mounted) setState(() => _lobby = lob);
    } catch (_) {
      _showToast(S.tr(lang, 'err_network_clean'));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _arenaAction(Map<String, dynamic> payload) async {
    if (_lobby == null || _busy) return;
    setState(() => _busy = true);
    final lang = ref.read(localeProvider);
    try {
      final lob = await ref.read(arenaRepositoryProvider).sendAction(
            code: _lobby!['code'].toString(),
            lang: lang,
            payload: payload,
          );
      if (mounted) {
        setState(() {
          _lobby = lob;
          if (lob['my_inspection'] is Map) {
            _myInspection = Map<String, dynamic>.from(
              lob['my_inspection'] as Map,
            );
            SoundFx.play(ref, Sfx.clue);
          }
        });
      }
      if (_lobby?['status'] == 'completed') {
        final won = (_lobby?['my_secret_role'] == 'fraudster') ==
            (_lobby?['winner_team'] == 'fraudster');
        SoundFx.play(ref, won ? Sfx.correct : Sfx.wrong);
        await ref.read(authProvider.notifier).refreshMe();
      }
    } catch (_) {
      _showToast(S.tr(lang, 'err_network_clean'));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  void _openRulesSheet() {
    final lang = ref.read(localeProvider);
    showModalBottomSheet<void>(
      context: context,
      backgroundColor: Colors.transparent,
      builder: (ctx) {
        final pal = CactusPalette.of(ctx);
        final rules = [
          (LucideIcons.fileWarning, S.tr(lang, 'mafia_step_1')),
          (LucideIcons.scanSearch, S.tr(lang, 'mafia_step_2')),
          (LucideIcons.vote, S.tr(lang, 'mafia_step_3')),
        ];
        return Container(
          padding: const EdgeInsets.fromLTRB(20, 14, 20, 28),
          decoration: BoxDecoration(
            color: pal.surface1,
            borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
            border: Border.all(color: pal.border, width: 1.5),
          ),
          child: SafeArea(
            top: false,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Center(
                  child: Container(
                    width: 42,
                    height: 4,
                    decoration: BoxDecoration(
                      color: pal.border,
                      borderRadius: BorderRadius.circular(2),
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                Text(
                  S.tr(lang, 'arena_card'),
                  style: const TextStyle(
                    fontSize: 19,
                    fontWeight: FontWeight.w900,
                  ),
                ),
                const SizedBox(height: 14),
                for (final r in rules) ...[
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Icon(r.$1, size: 19, color: pal.accentInk),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Text(
                          r.$2,
                          style: TextStyle(
                            fontSize: 14,
                            color: pal.inkSecondary,
                            height: 1.35,
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                ],
              ],
            ),
          ),
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);
    ref.listen<String>(localeProvider, (_, _) {
      if (_lobby != null) _refreshLobbyInLocale();
    });
    final pal = CactusPalette.of(context);

    return Column(
      children: [
        Container(
          padding: const EdgeInsets.fromLTRB(16, 10, 16, 10),
          decoration: BoxDecoration(
            color: pal.canvas,
            border: Border(bottom: BorderSide(color: pal.border, width: 1.2)),
          ),
          child: Row(
            children: [
              Icon(LucideIcons.users, size: 20, color: pal.accentInk),
              const SizedBox(width: 8),
              Text(
                S.tr(lang, 'arena_card'),
                style: const TextStyle(
                  fontSize: 19,
                  fontWeight: FontWeight.w900,
                ),
              ),
              const Spacer(),
              CactusPressable(
                onTap: _openRulesSheet,
                child: Container(
                  width: 36,
                  height: 36,
                  decoration: BoxDecoration(
                    color: pal.surface1,
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(color: pal.border),
                  ),
                  child: Icon(
                    LucideIcons.circleHelp,
                    size: 18,
                    color: pal.inkPrimary,
                  ),
                ),
              ),
            ],
          ),
        ),
        Expanded(
          child: _lobby == null
              ? _buildEntryView(lang, pal)
              : _buildMafiaTableView(lang, pal),
        ),
      ],
    );
  }

  Widget _buildEntryView(String lang, CactusPalette pal) {
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 28),
      children: [
        // 1. Mafia Deduction Table Hero Card
        CactusCard(
          glowLime: true,
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Row(
                children: [
                  Container(
                    width: 48,
                    height: 48,
                    decoration: BoxDecoration(
                      color: CactusColors.lime.withValues(alpha: 0.16),
                      borderRadius: BorderRadius.circular(14),
                    ),
                    child: Icon(
                      LucideIcons.scanSearch,
                      color: pal.accentInk,
                      size: 24,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          S.tr(lang, 'mafia_table_title'),
                          style: const TextStyle(
                            fontSize: 19,
                            fontWeight: FontWeight.w900,
                          ),
                        ),
                        const SizedBox(height: 2),
                        Text(
                          S.tr(lang, 'arena_sub'),
                          style: TextStyle(
                            fontSize: 12.5,
                            fontWeight: FontWeight.w700,
                            color: pal.inkMuted,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Text(
                S.tr(lang, 'mafia_intro'),
                style: TextStyle(
                  fontSize: 13.5,
                  color: pal.inkSecondary,
                  height: 1.4,
                ),
              ),
              const SizedBox(height: 14),
              CactusButton(
                label: S.tr(lang, 'quick_mafia'),
                icon: LucideIcons.play,
                loading: _busy,
                onPressed: _quickStartMafia,
              ),
              const SizedBox(height: 10),
              CactusButton(
                label: S.tr(lang, 'create_lobby'),
                icon: LucideIcons.plus,
                isPrimary: false,
                compact: true,
                loading: _busy,
                onPressed: _createRoom,
              ),
            ],
          ),
        ),
        const SizedBox(height: 12),

        // 2. Join Multiplayer Table by Code
        CactusCard(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                S.tr(lang, 'join_code'),
                style: const TextStyle(
                  fontSize: 15,
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 10),
              Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: _codeCtrl,
                      textCapitalization: TextCapitalization.characters,
                      style: CactusTheme.mono(
                        size: 14,
                        weight: FontWeight.w800,
                      ),
                      decoration: const InputDecoration(
                        hintText: 'CCT-4820',
                        isDense: true,
                      ),
                    ),
                  ),
                  const SizedBox(width: 10),
                  CactusButton(
                    label: S.tr(lang, 'join_btn'),
                    icon: LucideIcons.arrowRight,
                    isPrimary: false,
                    compact: true,
                    loading: _busy,
                    onPressed: () => _joinRoom(_codeCtrl.text),
                  ),
                ],
              ),
            ],
          ),
        ),
        const SizedBox(height: 12),

        // 3. Live Phone Call Vishing Practice
        CactusCard(
          padding: const EdgeInsets.all(16),
          borderColor: CactusColors.info.withValues(alpha: 0.45),
          onTap: () {
            Navigator.of(context).push(
              MaterialPageRoute<void>(
                builder: (_) => const VoiceVishingScreen(),
              ),
            );
          },
          child: Row(
            children: [
              Container(
                width: 46,
                height: 46,
                decoration: BoxDecoration(
                  color: CactusColors.info.withValues(alpha: 0.14),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: const Icon(
                  LucideIcons.phoneCall,
                  color: CactusColors.info,
                  size: 22,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      S.tr(lang, 'live_call_title'),
                      style: const TextStyle(
                        fontSize: 15.5,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      S.tr(lang, 'live_call_sub'),
                      style: TextStyle(fontSize: 12.5, color: pal.inkMuted),
                    ),
                  ],
                ),
              ),
              Icon(LucideIcons.chevronRight, size: 18, color: pal.inkMuted),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildMafiaTableView(String lang, CactusPalette pal) {
    final status = (_lobby!['status'] ?? 'waiting').toString();
    final code = (_lobby!['code'] ?? '').toString();
    final caseTitle = (_lobby!['case_title'] ?? '').toString();
    final caseIncident = (_lobby!['case_incident'] ?? '').toString();
    final isFraudster = (_lobby!['my_secret_role'] ?? 'bank_staff') == 'fraudster';
    final roleColor = isFraudster ? CactusColors.danger : pal.accentInk;
    final myName = (ref.read(authProvider).user?['display_name'] ??
            ref.read(authProvider).user?['username'] ??
            '')
        .toString();

    final parts = List<Map<String, dynamic>>.from(
      ((_lobby!['participants'] as List?) ?? const [])
          .whereType<Map>()
          .map((e) => Map<String, dynamic>.from(e)),
    );
    final messages = List<Map<String, dynamic>>.from(
      ((_lobby!['messages'] as List?) ?? const [])
          .whereType<Map>()
          .map((e) => Map<String, dynamic>.from(e)),
    );

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
      children: [
        // 1. Table Header + Copy Code + Close
        Row(
          children: [
            Expanded(
              child: CactusPressable(
                onTap: () async {
                  await Clipboard.setData(ClipboardData(text: code));
                  _showToast('${S.tr(lang, 'code_copied')}: $code');
                },
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      caseTitle.isNotEmpty ? caseTitle : '${S.tr(lang, 'arena_room')} $code',
                      style: const TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.w900,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Row(
                      children: [
                        Text(
                          code,
                          style: CactusTheme.mono(size: 12, color: pal.inkMuted),
                        ),
                        const SizedBox(width: 5),
                        Icon(LucideIcons.copy, size: 13, color: pal.inkMuted),
                      ],
                    ),
                  ],
                ),
              ),
            ),
            CactusPressable(
              onTap: () {
                _disconnectWs();
                setState(() {
                  _lobby = null;
                  _myInspection = null;
                });
              },
              child: Container(
                width: 36,
                height: 36,
                decoration: BoxDecoration(
                  color: pal.surface1,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: pal.border),
                ),
                child: Icon(LucideIcons.x, size: 18, color: pal.inkSecondary),
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),

        // Waiting Lobby state
        if (status == 'waiting') ...[
          CactusCard(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  '${S.tr(lang, 'arena_players')} (${parts.length}/4)',
                  style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 12),
                Wrap(
                  spacing: 12,
                  runSpacing: 10,
                  children: parts
                      .map(
                        (p) => Chip(
                          avatar: CactusAgentAvatar(
                            seed: p['username'].toString(),
                            label: p['username'].toString(),
                            size: 24,
                          ),
                          label: Text(
                            p['username'].toString(),
                            style: const TextStyle(fontWeight: FontWeight.w700),
                          ),
                        ),
                      )
                      .toList(),
                ),
                const SizedBox(height: 16),
                Row(
                  children: [
                    Expanded(
                      child: CactusButton(
                        label: S.tr(lang, 'add_bot'),
                        isPrimary: false,
                        compact: true,
                        onPressed: parts.length >= 4
                            ? null
                            : () => _joinRoom(code, addBot: true),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: CactusButton(
                        label: S.tr(lang, 'start_match'),
                        icon: LucideIcons.play,
                        compact: true,
                        loading: _busy,
                        onPressed: _startMatch,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ] else ...[
          // 2. Incident Briefing + Secret Role Card
          CactusCard(
            padding: const EdgeInsets.all(16),
            borderColor: roleColor.withValues(alpha: 0.45),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                      decoration: BoxDecoration(
                        color: roleColor.withValues(alpha: 0.14),
                        borderRadius: BorderRadius.circular(8),
                      ),
                      child: Text(
                        '${S.tr(lang, 'arena_your_role')}: ${isFraudster ? S.tr(lang, 'role_fraudster') : S.tr(lang, 'role_staff')}',
                        style: TextStyle(
                          fontSize: 11.5,
                          fontWeight: FontWeight.w900,
                          color: roleColor,
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 10),
                Text(
                  caseIncident,
                  style: TextStyle(
                    fontSize: 14,
                    fontWeight: FontWeight.w600,
                    color: pal.inkPrimary,
                    height: 1.45,
                  ),
                ),
                if (status == 'active') ...[
                  const SizedBox(height: 12),
                  Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: pal.surface2,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Icon(LucideIcons.lightbulb, size: 16, color: CactusColors.warning),
                        const SizedBox(width: 8),
                        Expanded(
                          child: Text(
                            S.tr(lang, isFraudster ? 'arena_hint_fraud' : 'arena_hint_detail'),
                            style: TextStyle(fontSize: 12.5, color: pal.inkSecondary, height: 1.35),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ],
            ),
          ),

          // Completed Match Result Banner
          if (status == 'completed') ...[
            const SizedBox(height: 12),
            CactusCard(
              padding: const EdgeInsets.all(16),
              borderColor: _lobby!['winner_team'] == 'bank_staff'
                  ? pal.accentInk
                  : CactusColors.danger,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(
                    _lobby!['winner_team'] == 'bank_staff'
                        ? S.tr(lang, 'team_staff_won')
                        : S.tr(lang, 'team_fraud_won'),
                    style: TextStyle(
                      fontSize: 17,
                      fontWeight: FontWeight.w900,
                      color: _lobby!['winner_team'] == 'bank_staff'
                          ? pal.accentInk
                          : CactusColors.danger,
                    ),
                  ),
                  if (_lobby!['fraudster_username'] != null) ...[
                    const SizedBox(height: 4),
                    Text(
                      '${S.tr(lang, 'role_fraudster')}: ${_lobby!['fraudster_username']}',
                      style: TextStyle(
                        fontSize: 13.5,
                        fontWeight: FontWeight.w700,
                        color: pal.inkSecondary,
                      ),
                    ),
                  ],
                  const SizedBox(height: 12),
                  CactusButton(
                    label: S.tr(lang, 'quick_mafia'),
                    icon: LucideIcons.rotateCcw,
                    compact: true,
                    loading: _busy,
                    onPressed: _quickStartMafia,
                  ),
                ],
              ),
            ),
          ],

          // Forensic Check Result Banner (1x per match)
          if (_myInspection != null) ...[
            const SizedBox(height: 12),
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: (_myInspection!['suspicious'] == true
                        ? CactusColors.danger
                        : CactusColors.info)
                    .withValues(alpha: 0.14),
                borderRadius: BorderRadius.circular(14),
                border: Border.all(
                  color: (_myInspection!['suspicious'] == true
                          ? CactusColors.danger
                          : CactusColors.info)
                      .withValues(alpha: 0.5),
                ),
              ),
              child: Row(
                children: [
                  Icon(
                    _myInspection!['suspicious'] == true
                        ? LucideIcons.triangleAlert
                        : LucideIcons.shieldCheck,
                    size: 18,
                    color: _myInspection!['suspicious'] == true
                        ? CactusColors.danger
                        : CactusColors.info,
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      _myInspection!['clue'].toString(),
                      style: const TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ],

          const SizedBox(height: 16),

          // 3. Suspects & Alibis Table
          Row(
            children: [
              Text(
                S.tr(lang, 'mafia_suspects_header'),
                style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w900),
              ),
              const Spacer(),
              if (_myInspection == null && status == 'active')
                Text(
                  S.tr(lang, 'mafia_one_check_hint'),
                  style: TextStyle(
                    fontSize: 11.5,
                    fontWeight: FontWeight.w700,
                    color: CactusColors.info,
                  ),
                ),
            ],
          ),
          const SizedBox(height: 10),
          ...parts.map((p) {
            final uname = p['username'].toString();
            final isMe = uname == myName;
            final alibi = (p['alibi'] ?? '').toString();
            final revealed = p['revealed_role']?.toString();
            final revealedFraud = revealed == 'fraudster';

            return Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: CactusCard(
                padding: const EdgeInsets.all(14),
                borderColor: revealedFraud
                    ? CactusColors.danger
                    : (isMe ? pal.accentInk.withValues(alpha: 0.4) : null),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        CactusAgentAvatar(seed: uname, label: uname, size: 36),
                        const SizedBox(width: 10),
                        Expanded(
                          child: Text(
                            isMe ? '$uname (${S.tr(lang, 'you_tag')})' : uname,
                            style: const TextStyle(
                              fontSize: 15,
                              fontWeight: FontWeight.w900,
                            ),
                          ),
                        ),
                        if (revealed == null && p['has_voted'] == true)
                          Padding(
                            padding: const EdgeInsets.only(left: 6),
                            child: Icon(LucideIcons.vote, size: 16, color: pal.inkMuted),
                          ),
                        if (revealed != null)
                          Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 8,
                              vertical: 3,
                            ),
                            decoration: BoxDecoration(
                              color: (revealedFraud
                                      ? CactusColors.danger
                                      : pal.accentInk)
                                  .withValues(alpha: 0.16),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Text(
                              revealedFraud
                                  ? S.tr(lang, 'choice_scam')
                                  : S.tr(lang, 'choice_safe'),
                              style: TextStyle(
                                fontSize: 11,
                                fontWeight: FontWeight.w900,
                                color: revealedFraud
                                    ? CactusColors.danger
                                    : pal.accentInk,
                              ),
                            ),
                          ),
                      ],
                    ),
                    if (alibi.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      Container(
                        width: double.infinity,
                        padding: const EdgeInsets.fromLTRB(12, 8, 10, 8),
                        decoration: BoxDecoration(
                          color: pal.surface2,
                          borderRadius: BorderRadius.circular(10),
                          border: Border(
                            left: BorderSide(
                              color: revealedFraud ? CactusColors.danger : pal.border,
                              width: 3,
                            ),
                          ),
                        ),
                        child: Text(
                          '«$alibi»',
                          style: TextStyle(
                            fontSize: 13.5,
                            color: pal.inkPrimary,
                            height: 1.4,
                          ),
                        ),
                      ),
                    ],
                    if (!isMe && status == 'active') ...[
                      const SizedBox(height: 10),
                      Wrap(
                        spacing: 8,
                        runSpacing: 8,
                        children: [
                          _SmallActionPill(
                            icon: LucideIcons.messageSquare,
                            label: S.tr(lang, 'ask_alibi_btn'),
                            color: pal.inkPrimary,
                            onTap: _busy
                                ? null
                                : () => _arenaAction({
                                      'action': 'question_suspect',
                                      'target_username': uname,
                                    }),
                          ),
                          if (_myInspection == null)
                            _SmallActionPill(
                              icon: LucideIcons.scanSearch,
                              label: S.tr(lang, 'inspect_player'),
                              color: CactusColors.info,
                              onTap: _busy
                                  ? null
                                  : () => _arenaAction({
                                        'action': 'inspect_player',
                                        'target_username': uname,
                                      }),
                            ),
                          _SmallActionPill(
                            icon: LucideIcons.gavel,
                            label: S.tr(lang, 'accuse_vote_btn'),
                            color: CactusColors.danger,
                            onTap: _busy ? null : () => _confirmAccuse(uname, lang),
                          ),
                        ],
                      ),
                    ],
                  ],
                ),
              ),
            );
          }),

          const SizedBox(height: 10),

          // 4. Interrogation Transcript & Question Box
          Text(
            S.tr(lang, 'interrogation_log'),
            style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w900),
          ),
          const SizedBox(height: 8),
          Container(
            constraints: const BoxConstraints(minHeight: 110, maxHeight: 280),
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: pal.surface1,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: pal.border),
            ),
            child: ListView.builder(
              shrinkWrap: true,
              itemCount: messages.length,
              itemBuilder: (_, idx) {
                final m = messages[idx];
                final isSys = m['type'] == 'system';
                final sender = (m['sender'] ?? '').toString();
                if (isSys) {
                  return Padding(
                    padding: const EdgeInsets.symmetric(vertical: 5),
                    child: Text(
                      m['content'].toString(),
                      textAlign: TextAlign.center,
                      style: TextStyle(fontSize: 11.5, color: pal.inkMuted, height: 1.35),
                    ),
                  );
                }
                final mine = sender == myName;
                return Align(
                  alignment: mine ? Alignment.centerRight : Alignment.centerLeft,
                  child: Container(
                    constraints: const BoxConstraints(maxWidth: 300),
                    margin: const EdgeInsets.only(bottom: 6),
                    padding: const EdgeInsets.fromLTRB(11, 7, 11, 8),
                    decoration: BoxDecoration(
                      color: mine ? pal.accentSubtle : pal.surface2,
                      borderRadius: BorderRadius.circular(14),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        if (!mine)
                          Text(
                            sender,
                            style: TextStyle(fontSize: 11, fontWeight: FontWeight.w800, color: pal.inkSecondary),
                          ),
                        Text(
                          m['content'].toString(),
                          style: TextStyle(fontSize: 13, color: pal.inkPrimary, height: 1.35),
                        ),
                      ],
                    ),
                  ),
                );
              },
            ),
          ),
          if (status == 'active') ...[
            const SizedBox(height: 10),
            Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _msgCtrl,
                    decoration: InputDecoration(
                      hintText: S.tr(lang, 'chat_hint'),
                      isDense: true,
                    ),
                    onSubmitted: (_) => _sendChat(),
                  ),
                ),
                const SizedBox(width: 8),
                CactusPressable(
                  onTap: _busy ? null : _sendChat,
                  child: Container(
                    width: 44,
                    height: 44,
                    decoration: BoxDecoration(
                      color: CactusColors.lime,
                      borderRadius: BorderRadius.circular(13),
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
          ],
        ],
      ],
    );
  }

  /// Voting is final for the round, so it asks first.
  Future<void> _confirmAccuse(String uname, String lang) async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(S.tr(lang, 'arena_accuse_title').replaceAll('{name}', uname)),
        content: Text(S.tr(lang, 'arena_accuse_body')),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: Text(S.tr(lang, 'cancel'))),
          TextButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: Text(
              S.tr(lang, 'accuse_vote_btn'),
              style: const TextStyle(color: CactusColors.danger, fontWeight: FontWeight.w800),
            ),
          ),
        ],
      ),
    );
    if (ok == true) {
      _arenaAction({'action': 'vote_suspect', 'suspect_username': uname});
    }
  }

  void _sendChat() {
    final txt = _msgCtrl.text.trim();
    if (txt.isEmpty) return;
    _msgCtrl.clear();
    _arenaAction({'action': 'chat', 'content': txt});
  }
}

class _SmallActionPill extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color color;
  final VoidCallback? onTap;

  const _SmallActionPill({
    required this.icon,
    required this.label,
    required this.color,
    this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CactusPressable(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
        decoration: BoxDecoration(
          color: color == pal.inkPrimary
              ? pal.surface2
              : color.withValues(alpha: 0.14),
          borderRadius: BorderRadius.circular(10),
          border: Border.all(
            color: color == pal.inkPrimary
                ? pal.border
                : color.withValues(alpha: 0.45),
          ),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 13.5, color: color),
            const SizedBox(width: 5),
            Text(
              label,
              style: TextStyle(
                fontSize: 12,
                fontWeight: FontWeight.w800,
                color: color,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
