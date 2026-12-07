import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../../core/audio/sound_fx.dart';
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/app_tour.dart';
import '../../core/widgets/cactus_mascot.dart';
import '../../core/widgets/cactus_widgets.dart';
import '../../core/widgets/reputation_badge.dart';
import '../../core/widgets/duo_widgets.dart';
import '../../core/widgets/user_avatar.dart';
import '../../main.dart';
import '../achievements/trophies_cabinet_screen.dart';
import '../investigation/investigation_screen.dart';

class HomeCommandScreen extends ConsumerStatefulWidget {
  const HomeCommandScreen({super.key});

  @override
  ConsumerState<HomeCommandScreen> createState() => _HomeCommandScreenState();
}

class _HomeCommandScreenState extends ConsumerState<HomeCommandScreen> {
  Map<String, dynamic>? _daily;
  List<Map<String, dynamic>> _scenarios = [];
  Map<String, dynamic>? _seasonalBoss;
  bool _loading = true;
  String _channelFilter = 'all';

  @override
  void initState() {
    super.initState();
    Future.microtask(() {
      final lang = ref.read(localeProvider);
      _load(lang);
      _checkTeammateNotifications(lang);
    });
  }

  Future<void> _load(String lang) async {
    final repo = ref.read(progressionRepositoryProvider);
    var fresh = false;
    setState(() => _loading = _scenarios.isEmpty);
    if (_scenarios.isEmpty) {
      // Draw the last known cases at once; the fresh list replaces them below.
      repo.fetchHomeBundle(lang, cachedOnly: true).then((cached) {
        if (!mounted || fresh) return;
        setState(() {
          _daily = cached.daily;
          _scenarios = cached.scenarios;
          _seasonalBoss = cached.seasonalBoss;
          _loading = false;
        });
      }).catchError((_) {});
    }
    try {
      final bundle = await repo.fetchHomeBundle(lang);
      fresh = true;
      if (!mounted) return;
      setState(() {
        _daily = bundle.daily;
        _scenarios = bundle.scenarios;
        _seasonalBoss = bundle.seasonalBoss;
        _loading = false;
      });
      // First login on this device: walk the player through the main areas.
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted && ref.read(shellTabProvider) == 0) maybeShowAppTour(context, ref);
      });
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _checkTeammateNotifications(String lang) async {
    try {
      final repo = ref.read(progressionRepositoryProvider);
      final items = await repo.fetchTeammateNotifications(lang);
      if (!mounted || items.isEmpty) return;
      await repo.markTeammateNotificationsSeen();
      if (!mounted) return;
      final first = items.first['headline'].toString();
      final more = items.length > 1 ? ' (+${items.length - 1})' : '';
      ScaffoldMessenger.maybeOf(context)?.showSnackBar(
        SnackBar(
          behavior: SnackBarBehavior.floating,
          duration: const Duration(seconds: 5),
          content: Row(
            children: [
              const Icon(LucideIcons.award, size: 18, color: CactusColors.lime),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  '${S.tr(lang, 'teammate_notif_prefix')} $first$more',
                  style: const TextStyle(fontWeight: FontWeight.w700),
                ),
              ),
            ],
          ),
        ),
      );
    } catch (_) {}
  }

  Future<void> _launchCase({
    String? templateId,
    String? channel,
    bool isDaily = false,
  }) async {
    SoundFx.play(ref, Sfx.tap, volume: 0.5);
    await Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) => InvestigationScreen(
          templateId: templateId,
          channel: channel,
          isDaily: isDaily,
        ),
      ),
    );
    if (!mounted) return;
    await ref.read(authProvider.notifier).refreshMe();
    await _load(ref.read(localeProvider));
  }

  IconData _channelIcon(String ch) {
    switch (ch) {
      case 'phone_call':
        return LucideIcons.phoneCall;
      case 'transaction':
        return LucideIcons.arrowLeftRight;
      case 'document':
        return LucideIcons.fileText;
      default:
        return LucideIcons.mailWarning;
    }
  }

  String _channelLabel(String lang, String ch) {
    switch (ch) {
      case 'phone_call':
        return S.tr(lang, 'ch_call');
      case 'transaction':
        return S.tr(lang, 'ch_wire');
      case 'document':
        return S.tr(lang, 'ch_doc');
      default:
        return S.tr(lang, 'ch_msg');
    }
  }

  String _difficultyLabel(String lang, String diff) {
    switch (diff) {
      case 'boss':
        return 'BOSS';
      case 'expert':
        return S.tr(lang, 'diff_expert');
      case 'hard':
        return S.tr(lang, 'diff_hard');
      case 'medium':
        return S.tr(lang, 'diff_medium');
      default:
        return S.tr(lang, 'diff_easy');
    }
  }

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);
    ref.listen<String>(localeProvider, (_, next) => _load(next));

    final auth = ref.watch(authProvider);
    final user = auth.user ?? {};
    final stats = auth.stats;
    final pal = CactusPalette.of(context);

    final reputation = (stats['reputation'] as num?)?.toInt() ?? 12;
    final streak = (stats['current_streak'] as num?)?.toInt() ?? 0;
    final name = (user['display_name'] ?? user['username'] ?? '').toString();

    final filtered = _channelFilter == 'all'
        ? _scenarios
        : _scenarios.where((s) => s['channel'] == _channelFilter).toList();
    final clearedCount = _scenarios.where((s) => s['completed'] == true).length;
    final pct = _scenarios.isEmpty ? 0 : (clearedCount * 100 / _scenarios.length).round();

    return RefreshIndicator(
      color: CactusColors.lime,
      onRefresh: () async {
        await ref.read(authProvider.notifier).refreshMe();
        await _load(lang);
      },
      child: ListView(
        controller: TourKeys.homeScroll,
        physics: const AlwaysScrollableScrollPhysics(),
        padding: const EdgeInsets.fromLTRB(20, 16, 20, 28),
        children: [
          // Greeting header
          Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      S.tr(lang, 'home_welcome'),
                      style: TextStyle(fontSize: 13.5, color: pal.inkSecondary),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      name,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
                    ),
                  ],
                ),
              ),
              CactusCircleButton(
                icon: LucideIcons.award,
                onTap: () => Navigator.of(context).push(
                  MaterialPageRoute<void>(builder: (_) => const TrophiesCabinetScreen()),
                ),
              ),
              const SizedBox(width: 10),
              GestureDetector(
                key: TourKeys.profile,
                onTap: () => ref.read(shellTabProvider.notifier).state = 4,
                child: UserAvatar(seed: user['avatar_seed']?.toString(), size: 46),
              ),
            ],
          ),
          const SizedBox(height: 26),

          // Progress headline
          Text.rich(
            TextSpan(
              children: [
                TextSpan(
                  text: '$pct% ',
                  style: const TextStyle(color: CactusColors.lime),
                ),
                TextSpan(text: S.tr(lang, 'home_done_suffix')),
              ],
            ),
            style: const TextStyle(fontSize: 32, fontWeight: FontWeight.w800, letterSpacing: -0.6, height: 1.1),
          ),
          const SizedBox(height: 8),
          Row(
            children: [
              Text(
                '$streak ${S.tr(lang, 'home_streak_days')}',
                style: TextStyle(fontSize: 14, color: pal.inkSecondary),
              ),
              const SizedBox(width: 4),
              const Icon(Icons.local_fire_department_rounded, size: 17, color: Color(0xFFFF9600)),
              const Spacer(),
              CactusPressable(
                key: TourKeys.reputation,
                onTap: () => ref.read(shellTabProvider.notifier).state = 1,
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  decoration: BoxDecoration(
                    color: pal.surface2,
                    borderRadius: BorderRadius.circular(999),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      ReputationBadge(
                        reputation: reputation,
                        hallOfFame: stats['hall_of_fame_unlocked'] == true,
                        size: 14,
                      ),
                      const SizedBox(width: 5),
                      Text(
                        '${S.tr(lang, 'rep_short')} $reputation',
                        style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 22),

          // Channel filters
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            child: Row(
              children: [
                for (final entry in <(String, String)>[
                  ('all', S.tr(lang, 'filter_all')),
                  ('phishing', S.tr(lang, 'ch_msg')),
                  ('phone_call', S.tr(lang, 'ch_call')),
                  ('transaction', S.tr(lang, 'ch_wire')),
                  ('document', S.tr(lang, 'ch_doc')),
                ])
                  Padding(
                    padding: const EdgeInsets.only(right: 8),
                    child: CactusPillChip(
                      label: entry.$2,
                      selected: _channelFilter == entry.$1,
                      onTap: () => setState(() => _channelFilter = entry.$1),
                    ),
                  ),
              ],
            ),
          ),

          if (_loading && _scenarios.isEmpty)
            const Padding(
              padding: EdgeInsets.only(top: 60),
              child: Center(child: CircularProgressIndicator(color: CactusColors.lime)),
            )
          else ...[
            if (_daily != null && _daily!['scenario'] is Map) ...[
              const SizedBox(height: 26),
              CactusSectionHeader(title: S.tr(lang, 'home_daily')),
              const SizedBox(height: 12),
              KeyedSubtree(
                key: TourKeys.daily,
                child: _buildDailyCard(
                  lang,
                  Map<String, dynamic>.from(_daily!['scenario'] as Map),
                  _daily!['completed'] == true,
                ),
              ),
            ],
            if (_seasonalBoss != null) ...[
              const SizedBox(height: 12),
              _buildBossCard(lang, pal, _seasonalBoss!),
            ],
            const SizedBox(height: 26),
            CactusSectionHeader(
              title: S.tr(lang, 'case_desk_title'),
              action: '$clearedCount / ${_scenarios.length}',
            ),
            const SizedBox(height: 12),
            for (var i = 0; i < filtered.length; i++)
              i == 0
                  ? KeyedSubtree(key: TourKeys.cases, child: _buildCaseRow(lang, pal, filtered[i]))
                  : _buildCaseRow(lang, pal, filtered[i]),
          ],
        ],
      ),
    );
  }

  Widget _buildDailyCard(String lang, Map<String, dynamic> sc, bool completed) {
    const ink = Color(0xFF10171A);
    final channel = (sc['channel'] ?? 'phishing').toString();
    void open() => _launchCase(templateId: sc['id']?.toString(), isDaily: true);

    return CactusPressable(
      onTap: open,
      child: Container(
        padding: const EdgeInsets.fromLTRB(20, 20, 12, 20),
        decoration: BoxDecoration(
          color: CactusColors.lime,
          borderRadius: BorderRadius.circular(26),
        ),
        child: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    (sc['title'] ?? '').toString(),
                    maxLines: 3,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(
                      fontSize: 21,
                      fontWeight: FontWeight.w800,
                      height: 1.15,
                      letterSpacing: -0.3,
                      color: ink,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Row(
                    children: [
                      Icon(_channelIcon(channel), size: 14, color: ink.withValues(alpha: 0.7)),
                      const SizedBox(width: 5),
                      Text(
                        _channelLabel(lang, channel),
                        style: TextStyle(fontSize: 13, color: ink.withValues(alpha: 0.75)),
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                    decoration: BoxDecoration(
                      color: ink,
                      borderRadius: BorderRadius.circular(999),
                    ),
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Text(
                          completed ? S.tr(lang, 'case_reopen_btn') : S.tr(lang, 'home_start'),
                          style: const TextStyle(
                            fontSize: 13.5,
                            fontWeight: FontWeight.w700,
                            color: CactusColors.lime,
                          ),
                        ),
                        const SizedBox(width: 6),
                        Icon(
                          completed ? LucideIcons.rotateCcw : LucideIcons.arrowRight,
                          size: 15,
                          color: CactusColors.lime,
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(width: 6),
            CactusMascot(
              mood: completed ? CactusMood.trophy : CactusMood.detective,
              size: 104,
            ),
          ],
        ),
      ),
    );
  }

  /// Round trailing action used by list rows (play / done / locked).
  Widget _rowAction(CactusPalette pal, {required bool locked, required bool done}) {
    return Container(
      width: 46,
      height: 46,
      decoration: BoxDecoration(
        color: locked || done ? pal.surface2 : CactusColors.lime,
        shape: BoxShape.circle,
      ),
      child: Icon(
        locked ? LucideIcons.lock : (done ? LucideIcons.check : Icons.play_arrow_rounded),
        size: locked || done ? 18 : 26,
        color: locked ? pal.inkMuted : (done ? pal.accentInk : const Color(0xFF10171A)),
      ),
    );
  }

  Widget _buildBossCard(String lang, CactusPalette pal, Map<String, dynamic> boss) {
    final locked = boss['locked_by_reputation'] == true;
    final minRep = (boss['min_reputation_required'] as num?)?.toInt() ?? 80;
    final done = boss['completed'] == true;

    return CactusPressable(
      onTap: locked ? null : () => _launchCase(templateId: boss['id']?.toString()),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: pal.surface1,
          borderRadius: BorderRadius.circular(22),
        ),
        child: Row(
          children: [
            Container(
              width: 46,
              height: 46,
              decoration: BoxDecoration(color: pal.surface2, shape: BoxShape.circle),
              child: const Icon(LucideIcons.skull, size: 20, color: CactusColors.danger),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    S.tr(lang, 'seasonal_boss_label'),
                    style: const TextStyle(
                      fontSize: 11,
                      fontWeight: FontWeight.w700,
                      letterSpacing: 0.6,
                      color: CactusColors.danger,
                    ),
                  ),
                  const SizedBox(height: 3),
                  Text(
                    (boss['title'] ?? '').toString().replaceFirst(RegExp(r'^\[[^\]]*\]\s*'), ''),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600, height: 1.3),
                  ),
                  if (locked) ...[
                    const SizedBox(height: 3),
                    Text(
                      '${S.tr(lang, 'rep_required_prefix')} $minRep+',
                      style: TextStyle(fontSize: 12.5, color: pal.inkMuted),
                    ),
                  ],
                ],
              ),
            ),
            const SizedBox(width: 10),
            _rowAction(pal, locked: locked, done: done),
          ],
        ),
      ),
    );
  }

  Widget _buildCaseRow(String lang, CactusPalette pal, Map<String, dynamic> c) {
    final locked = c['locked_by_reputation'] == true;
    final done = c['completed'] == true;
    final minRep = (c['min_reputation_required'] as num?)?.toInt() ?? 0;
    final channel = (c['channel'] ?? 'phishing').toString();
    final diff = (c['difficulty'] ?? 'easy').toString();
    final stars = ref.watch(cactusCompanionProvider).stars[c['id']?.toString() ?? ''] ?? 0;

    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: CactusPressable(
        onTap: locked ? null : () => _launchCase(templateId: c['id']?.toString()),
        child: Opacity(
          opacity: locked ? 0.55 : 1.0,
          child: Container(
            padding: const EdgeInsets.fromLTRB(18, 14, 12, 14),
            decoration: BoxDecoration(
              color: pal.surface1,
              borderRadius: BorderRadius.circular(22),
            ),
            child: Row(
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        (c['title'] ?? '').toString(),
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(fontSize: 15.5, fontWeight: FontWeight.w600, height: 1.3),
                      ),
                      const SizedBox(height: 5),
                      Row(
                        children: [
                          Icon(_channelIcon(channel), size: 13, color: pal.accentInk),
                          const SizedBox(width: 5),
                          Flexible(
                            child: Text(
                              locked
                                  ? '${S.tr(lang, 'rep_required_prefix')} $minRep+'
                                  : '${_channelLabel(lang, channel)} · ${_difficultyLabel(lang, diff)}',
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: TextStyle(fontSize: 12.5, color: pal.accentInk),
                            ),
                          ),
                          if (done && stars > 0) ...[
                            const SizedBox(width: 8),
                            DuoStars(earned: stars, size: 12),
                          ],
                        ],
                      ),
                    ],
                  ),
                ),
                const SizedBox(width: 12),
                _rowAction(pal, locked: locked, done: done),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
