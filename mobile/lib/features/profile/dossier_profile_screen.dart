import 'dart:typed_data';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:share_plus/share_plus.dart';
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_widgets.dart';
import '../../core/widgets/app_tour.dart';
import '../../core/widgets/reputation_badge.dart';
import '../../core/widgets/user_avatar.dart';
import '../achievements/trophies_cabinet_screen.dart';
import '../auth/auth_form_screen.dart';
import '../investigation/investigation_screen.dart';
import '../../main.dart';

/// Detective Profile (`2x2 Statistics + XP This Week Chart + Achievements + Settings`).
class DossierProfileScreen extends ConsumerStatefulWidget {
  const DossierProfileScreen({super.key});

  @override
  ConsumerState<DossierProfileScreen> createState() => _DossierProfileScreenState();
}

class _DossierProfileScreenState extends ConsumerState<DossierProfileScreen> {
  Map<String, dynamic>? _overview;
  List<Map<String, dynamic>> _history = [];
  String? _loadedLang;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final lang = ref.read(localeProvider);
    if (_loadedLang != lang) {
      _loadedLang = lang;
      _load(lang);
    }
  }

  Future<void> _load(String lang) async {
    try {
      final bundle =
          await ref.read(progressionRepositoryProvider).fetchProfileBundle(lang);
      if (!mounted) return;
      setState(() {
        _overview = bundle.overview;
        _history = bundle.history;
      });
    } catch (_) {}
  }

  List<Map<String, dynamic>> _extractAllPerks(Map<String, dynamic> user) {
    final perksMap = Map<String, dynamic>.from(
      (_overview?['perks'] as Map?) ?? (user['perks'] as Map?) ?? {},
    );
    final treeMap = Map<String, dynamic>.from((perksMap['tree'] as Map?) ?? {});
    final list = <Map<String, dynamic>>[];
    for (final val in treeMap.values) {
      if (val is List) {
        for (final item in val) {
          if (item is Map) {
            list.add(Map<String, dynamic>.from(item));
          }
        }
      }
    }
    return list;
  }

  void _openAbilitiesSheet() {
    final lang = ref.read(localeProvider);
    final user = ref.read(authProvider).user ?? {};
    final allPerks = _extractAllPerks(user);
    final synergies = List<Map<String, dynamic>>.from(
      ((_overview?['synergies'] as List?) ?? (user['synergies'] as List?) ?? [])
          .whereType<Map>()
          .map((e) => Map<String, dynamic>.from(e)),
    );

    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (ctx) {
        final pal = CactusPalette.of(ctx);
        return DraggableScrollableSheet(
          initialChildSize: 0.74,
          maxChildSize: 0.92,
          minChildSize: 0.45,
          expand: false,
          builder: (_, scrollCtrl) => Container(
            padding: const EdgeInsets.fromLTRB(20, 14, 20, 24),
            decoration: BoxDecoration(
              color: pal.surface1,
              borderRadius: const BorderRadius.vertical(top: Radius.circular(28)),
              border: Border.all(color: pal.border),
            ),
            child: ListView(
              controller: scrollCtrl,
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
                const SizedBox(height: 18),
                Text(
                  S.tr(lang, 'synergies'),
                  style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 10),
                ...synergies.map((syn) {
                  final unlocked = syn['unlocked'] == true;
                  return Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: Container(
                      padding: const EdgeInsets.all(14),
                      decoration: BoxDecoration(
                        color: unlocked ? pal.accentTint : pal.surface2,
                        borderRadius: BorderRadius.circular(18),
                        border: Border.all(
                          color: unlocked
                              ? pal.accentInk.withValues(alpha: 0.45)
                              : pal.border,
                        ),
                      ),
                      child: Row(
                        children: [
                          Icon(
                            unlocked ? LucideIcons.sparkles : LucideIcons.lock,
                            size: 18,
                            color: unlocked ? pal.accentInk : pal.inkMuted,
                          ),
                          const SizedBox(width: 12),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  syn['name'].toString(),
                                  style: const TextStyle(
                                    fontWeight: FontWeight.w800,
                                    fontSize: 14,
                                  ),
                                ),
                                const SizedBox(height: 2),
                                Text(
                                  (syn['description'] ?? syn['effect'] ?? '').toString(),
                                  style: TextStyle(
                                    fontSize: 12,
                                    color: pal.inkSecondary,
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
                  );
                }),
                const SizedBox(height: 18),
                Text(
                  S.tr(lang, 'all_perks_title'),
                  style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 10),
                ...allPerks.map((pk) {
                  final unlocked = pk['unlocked'] == true;
                  final threshold = pk['threshold'] ?? 10;
                  return Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: Opacity(
                      opacity: unlocked ? 1.0 : 0.62,
                      child: Container(
                        padding: const EdgeInsets.all(13),
                        decoration: BoxDecoration(
                          color: unlocked ? pal.accentTint : pal.surface2,
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(
                            color: unlocked
                                ? pal.accentInk.withValues(alpha: 0.4)
                                : pal.border,
                          ),
                        ),
                        child: Row(
                          children: [
                            Icon(
                              unlocked ? Icons.bolt_rounded : LucideIcons.lock,
                              size: 16,
                              color: unlocked ? pal.accentInk : pal.inkMuted,
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    pk['name'].toString(),
                                    style: const TextStyle(
                                      fontWeight: FontWeight.w700,
                                      fontSize: 13.5,
                                    ),
                                  ),
                                  const SizedBox(height: 2),
                                  Text(
                                    (pk['description'] ?? pk['effect'] ?? '')
                                        .toString(),
                                    style: TextStyle(
                                      fontSize: 12,
                                      color: pal.inkSecondary,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                            const SizedBox(width: 8),
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 8,
                                vertical: 3,
                              ),
                              decoration: BoxDecoration(
                                color: pal.surface1,
                                borderRadius: BorderRadius.circular(8),
                                border: Border.all(color: pal.border),
                              ),
                              child: Text(
                                'Lv.$threshold',
                                style: CactusTheme.mono(
                                  size: 10.5,
                                  weight: FontWeight.w800,
                                  color: unlocked ? pal.accentInk : pal.inkMuted,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                  );
                }),
              ],
            ),
          ),
        );
      },
    );
  }

  void _openArchiveSheet() {
    final lang = ref.read(localeProvider);
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (ctx) {
        final pal = CactusPalette.of(ctx);
        return DraggableScrollableSheet(
          initialChildSize: 0.68,
          maxChildSize: 0.90,
          minChildSize: 0.45,
          expand: false,
          builder: (_, scrollCtrl) => Container(
            padding: const EdgeInsets.fromLTRB(20, 14, 20, 24),
            decoration: BoxDecoration(
              color: pal.surface1,
              borderRadius: const BorderRadius.vertical(top: Radius.circular(28)),
              border: Border.all(color: pal.border),
            ),
            child: ListView(
              controller: scrollCtrl,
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
                Text(
                  S.tr(lang, 'case_archive'),
                  style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 12),
                if (_history.isEmpty)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 28),
                    child: Text(
                      S.tr(lang, 'empty_archive_sub'),
                      textAlign: TextAlign.center,
                      style: TextStyle(fontSize: 13.5, color: pal.inkMuted),
                    ),
                  )
                else
                  ..._history.map((h) {
                    final won = h['verdict_correct'] == true;
                    final canReplay = h['can_replay_detective_mode'] == true;
                    return Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: Container(
                        padding: const EdgeInsets.all(13),
                        decoration: BoxDecoration(
                          color: pal.surface2,
                          borderRadius: BorderRadius.circular(16),
                        ),
                        child: Row(
                          children: [
                            Icon(
                              won ? LucideIcons.circleCheck : LucideIcons.circleX,
                              size: 18,
                              color: won ? pal.accentInk : CactusColors.danger,
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    h['title'].toString(),
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                    style: const TextStyle(
                                      fontWeight: FontWeight.w700,
                                      fontSize: 13.5,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                            if (canReplay)
                              CactusPressable(
                                onTap: () {
                                  Navigator.pop(ctx);
                                  Navigator.of(context).push(
                                    MaterialPageRoute<void>(
                                      builder: (_) => InvestigationScreen(
                                        replaySessionId: h['session_id'].toString(),
                                      ),
                                    ),
                                  );
                                },
                                child: Container(
                                  padding: const EdgeInsets.symmetric(
                                    horizontal: 10,
                                    vertical: 6,
                                  ),
                                  decoration: BoxDecoration(
                                    color: pal.accentSubtle,
                                    borderRadius: BorderRadius.circular(10),
                                  ),
                                  child: Text(
                                    S.tr(lang, 'replay_free'),
                                    style: TextStyle(
                                      fontSize: 11,
                                      fontWeight: FontWeight.w700,
                                      color: pal.accentInk,
                                    ),
                                  ),
                                ),
                              ),
                          ],
                        ),
                      ),
                    );
                  }),
              ],
            ),
          ),
        );
      },
    );
  }

  Future<void> _openTeamAnalyticsSheet(String lang) async {
    Map<String, dynamic>? data;
    try {
      final res = await ref.read(apiClientProvider).dio.get('/api/v1/auth/team-analytics/');
      data = Map<String, dynamic>.from(res.data as Map);
    } catch (_) {}
    if (!mounted) return;
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (ctx) {
        final pal = CactusPalette.of(ctx);
        final org = data?['organization'] as Map?;
        final agg = Map<String, dynamic>.from((data?['aggregate_stats'] as Map?) ?? {});
        final depts = List<Map<String, dynamic>>.from(
          ((data?['departments'] as List?) ?? []).whereType<Map>().map((e) => Map<String, dynamic>.from(e)),
        );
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
                    decoration: BoxDecoration(color: pal.border, borderRadius: BorderRadius.circular(2)),
                  ),
                ),
                const SizedBox(height: 14),
                Text(
                  org != null ? org['name'].toString() : S.tr(lang, 'team_analytics_title'),
                  style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w900),
                ),
                const SizedBox(height: 4),
                Text(
                  S.tr(lang, 'team_analytics_sub'),
                  style: TextStyle(fontSize: 13, color: pal.inkMuted),
                ),
                const SizedBox(height: 14),
                if (agg.isEmpty)
                  Text(S.tr(lang, 'no_data'), style: TextStyle(color: pal.inkMuted))
                else ...[
                  Row(
                    children: [
                      Expanded(child: _MiniStatPill(label: S.tr(lang, 'reputation'), value: '${agg['reputation'] ?? 0}', color: CactusColors.warning)),
                      const SizedBox(width: 8),
                      Expanded(child: _MiniStatPill(label: S.tr(lang, 'stat_awareness'), value: '${agg['awareness'] ?? 0}', color: CactusColors.lime)),
                    ],
                  ),
                  const SizedBox(height: 8),
                  Row(
                    children: [
                      Expanded(child: _MiniStatPill(label: S.tr(lang, 'stat_intuition'), value: '${agg['intuition'] ?? 0}', color: const Color(0xFFA855F7))),
                      const SizedBox(width: 8),
                      Expanded(child: _MiniStatPill(label: S.tr(lang, 'stat_speed'), value: '${agg['speed'] ?? 0}', color: const Color(0xFFF97316))),
                      const SizedBox(width: 8),
                      Expanded(child: _MiniStatPill(label: S.tr(lang, 'stat_resilience'), value: '${agg['resilience'] ?? 0}', color: CactusColors.danger)),
                    ],
                  ),
                  if (depts.isNotEmpty) ...[
                    const SizedBox(height: 14),
                    ...depts.take(4).map((d) => Padding(
                      padding: const EdgeInsets.only(bottom: 6),
                      child: Row(
                        children: [
                          Expanded(child: Text(d['name'].toString(), style: const TextStyle(fontWeight: FontWeight.w700))),
                          Text('${d['members_count']} • ${S.tr(lang, 'rep_short')} ${d['avg_reputation']}', style: CactusTheme.mono(size: 12, color: pal.inkMuted)),
                        ],
                      ),
                    )),
                  ],
                ],
              ],
            ),
          ),
        );
      },
    );
  }

  void _openCertificateSheet({
    required String lang,
    required String name,
    required String certId,
    required int reputation,
    required int awareness,
    required int intuition,
    required int speed,
    required int resilience,
  }) {
    final boundaryKey = GlobalKey();
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (ctx) {
        final pal = CactusPalette.of(ctx);
        return Container(
          padding: const EdgeInsets.fromLTRB(20, 14, 20, 28),
          decoration: BoxDecoration(
            color: pal.surface1,
            borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
            border: Border.all(color: CactusColors.warning, width: 1.5),
          ),
          child: SafeArea(
            top: false,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                RepaintBoundary(
                  key: boundaryKey,
                  child: Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(20),
                    decoration: BoxDecoration(
                      color: const Color(0xFF0E1410),
                      borderRadius: BorderRadius.circular(18),
                      border: Border.all(color: CactusColors.warning, width: 2),
                    ),
                    child: Column(
                      children: [
                        const Icon(LucideIcons.crown, size: 34, color: CactusColors.warning),
                        const SizedBox(height: 8),
                        const Text(
                          'CACTUS HALL OF FAME',
                          style: TextStyle(color: CactusColors.warning, fontSize: 13, fontWeight: FontWeight.w900, letterSpacing: 1.4),
                        ),
                        const SizedBox(height: 10),
                        Text(
                          name,
                          style: const TextStyle(color: Colors.white, fontSize: 22, fontWeight: FontWeight.w900),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          'Rep $reputation/100 • AW $awareness • IN $intuition • SP $speed • RE $resilience',
                          style: const TextStyle(color: Color(0xFFA7F3D0), fontSize: 11.5, fontWeight: FontWeight.w600),
                        ),
                        const SizedBox(height: 10),
                        Text(
                          certId,
                          style: CactusTheme.mono(size: 12, color: CactusColors.warning),
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                CactusButton(
                  label: S.tr(lang, 'share'),
                  icon: LucideIcons.download,
                  onPressed: () async {
                    try {
                      final boundary = boundaryKey.currentContext?.findRenderObject() as RenderRepaintBoundary?;
                      if (boundary != null) {
                        final image = await boundary.toImage(pixelRatio: 2.5);
                        final byteData = await image.toByteData(format: ui.ImageByteFormat.png);
                        if (byteData != null) {
                          final Uint8List pngBytes = byteData.buffer.asUint8List();
                          await SharePlus.instance.share(
                            ShareParams(
                              text: 'Cactus Hall of Fame Certificate: $certId',
                              files: [XFile.fromData(pngBytes, mimeType: 'image/png', name: '$certId.png')],
                            ),
                          );
                          return;
                        }
                      }
                    } catch (_) {}
                  },
                ),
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
    ref.listen<String>(localeProvider, (_, next) => _load(next));

    final auth = ref.watch(authProvider);
    final user = auth.user ?? {};
    final stats = auth.stats;
    final pal = CactusPalette.of(context);
    final org = user['organization'] as Map?;

    final displayName =
        (user['display_name'] ?? user['username'] ?? 'Detective').toString();
    final handle = '@${(user['username'] ?? 'agent').toString().toLowerCase()}';
    final accuracy = ((stats['accuracy_pct'] as num?)?.round() ?? 100);
    final streak = (stats['current_streak'] as num?)?.toInt() ?? 0;
    final elo = (stats['elo'] as num?)?.toInt() ?? 800;
    final reputation = (stats['reputation'] as num?)?.toInt() ?? 12;
    final hof = stats['hall_of_fame_unlocked'] == true;

    final awareness = (stats['awareness'] as num?)?.toInt() ?? 5;
    final intuition = (stats['intuition'] as num?)?.toInt() ?? 5;
    final speed = (stats['speed'] as num?)?.toInt() ?? 5;
    final resilience = (stats['resilience'] as num?)?.toInt() ?? 5;

    final allPerks = _extractAllPerks(user);
    final unlockedPerksCount =
        allPerks.where((p) => p['unlocked'] == true).length;
    final certId = (stats['hall_of_fame_certificate_id'] ?? '').toString();

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(20, 14, 20, 6),
          child: Row(
            children: [
              // Profile is no longer a bottom-nav tab: it opens from the avatar on Home.
              CactusCircleButton(
                icon: LucideIcons.arrowLeft,
                onTap: () => ref.read(shellTabProvider.notifier).state = 0,
              ),
              const SizedBox(width: 12),
              Text(
                S.tr(lang, 'nav_profile'),
                style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w700),
              ),
              const Spacer(),
              CactusCircleButton(
                icon: LucideIcons.settings,
                onTap: () => showCactusSettingsSheet(
                  context,
                  onReplayTour: () {
                    ref.read(shellTabProvider.notifier).state = 0;
                    Future<void>.delayed(const Duration(milliseconds: 380), () {
                      if (!mounted) return;
                      maybeShowAppTour(this.context, ref, force: true);
                    });
                  },
                ),
              ),
            ],
          ),
        ),
        Expanded(
          child: RefreshIndicator(
            color: CactusColors.lime,
            onRefresh: () => _load(lang),
            child: Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 520),
                child: ListView(
                  physics: const AlwaysScrollableScrollPhysics(),
                  padding: const EdgeInsets.fromLTRB(20, 8, 20, 30),
                  children: [
                    // Identity
                    Center(
                      child: GestureDetector(
                        onTap: auth.isLoggedIn ? () => showAvatarPicker(context, ref) : null,
                        child: Stack(
                          clipBehavior: Clip.none,
                          children: [
                            Container(
                              padding: const EdgeInsets.all(4),
                              decoration: const BoxDecoration(
                                color: CactusColors.lime,
                                shape: BoxShape.circle,
                              ),
                              child: UserAvatar(seed: user['avatar_seed']?.toString(), size: 100),
                            ),
                            Positioned(
                              right: 0,
                              bottom: 2,
                              child: Container(
                                width: 32,
                                height: 32,
                                decoration: BoxDecoration(
                                  color: pal.surface2,
                                  shape: BoxShape.circle,
                                  border: Border.all(color: pal.canvas, width: 3),
                                ),
                                child: Icon(
                                  hof ? LucideIcons.crown : LucideIcons.pencil,
                                  size: 14,
                                  color: pal.accentInk,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                    const SizedBox(height: 14),
                    Text(
                      displayName,
                      textAlign: TextAlign.center,
                      style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w700),
                    ),
                    const SizedBox(height: 3),
                    Text(
                      org != null ? '$handle · ${org['name']}' : handle,
                      textAlign: TextAlign.center,
                      style: TextStyle(fontSize: 13.5, color: pal.inkSecondary),
                    ),
                    const SizedBox(height: 12),
                    Center(
                      child: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 7),
                        decoration: BoxDecoration(
                          color: pal.surface2,
                          borderRadius: BorderRadius.circular(999),
                        ),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            ReputationBadge(reputation: reputation, hallOfFame: hof, size: 14),
                            const SizedBox(width: 6),
                            Text(
                              S.reputationTierTitle(lang, reputation, hof: hof),
                              style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
                            ),
                          ],
                        ),
                      ),
                    ),

                    if (auth.isGuest) ...[
                      const SizedBox(height: 20),
                      CactusPressable(
                        onTap: () => Navigator.of(context).push(
                          MaterialPageRoute<void>(
                            builder: (_) => const AuthFormScreen(
                              initialRegister: true,
                              upgradeGuest: true,
                            ),
                          ),
                        ),
                        child: Container(
                          padding: const EdgeInsets.fromLTRB(18, 16, 12, 16),
                          decoration: BoxDecoration(
                            color: CactusColors.lime,
                            borderRadius: BorderRadius.circular(22),
                          ),
                          child: Row(
                            children: [
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      S.tr(lang, 'guest_upgrade_title'),
                                      style: const TextStyle(
                                        fontSize: 15,
                                        fontWeight: FontWeight.w700,
                                        color: Color(0xFF10171A),
                                      ),
                                    ),
                                    const SizedBox(height: 2),
                                    Text(
                                      S.tr(lang, 'guest_upgrade_sub'),
                                      maxLines: 2,
                                      overflow: TextOverflow.ellipsis,
                                      style: const TextStyle(fontSize: 12.5, color: Color(0xCC10171A)),
                                    ),
                                  ],
                                ),
                              ),
                              const SizedBox(width: 10),
                              Container(
                                width: 42,
                                height: 42,
                                decoration: const BoxDecoration(
                                  color: Color(0xFF10171A),
                                  shape: BoxShape.circle,
                                ),
                                child: const Icon(LucideIcons.arrowRight, size: 18, color: CactusColors.lime),
                              ),
                            ],
                          ),
                        ),
                      ),
                    ],

                    const SizedBox(height: 26),
                    CactusSectionHeader(title: S.tr(lang, 'statistics_header')),
                    const SizedBox(height: 12),
                    Row(
                      children: [
                        Expanded(
                          child: _StatTile(
                            icon: LucideIcons.shield,
                            value: '$reputation',
                            suffix: '/100',
                            label: S.tr(lang, 'reputation'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: _StatTile(
                            icon: LucideIcons.target,
                            value: '$accuracy',
                            suffix: '%',
                            label: S.tr(lang, 'accuracy'),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: _StatTile(
                            icon: Icons.local_fire_department_rounded,
                            iconColor: const Color(0xFFFF9600),
                            value: '$streak',
                            label: S.tr(lang, 'streak'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: _StatTile(
                            icon: LucideIcons.activity,
                            value: '$elo',
                            label: 'ELO',
                          ),
                        ),
                      ],
                    ),

                    const SizedBox(height: 26),
                    CactusSectionHeader(title: S.tr(lang, 'skills_title')),
                    const SizedBox(height: 12),
                    // the diamond radar shows the player's shape at a glance,
                    // the tiles below give exact values. Stat colours follow the GDD.
                    Container(
                      padding: const EdgeInsets.symmetric(vertical: 14),
                      decoration: BoxDecoration(
                        color: pal.surface1,
                        borderRadius: BorderRadius.circular(22),
                      ),
                      child: Center(
                        child: DiamondRadarChart(
                          awareness: awareness,
                          intuition: intuition,
                          speed: speed,
                          resilience: resilience,
                          lang: lang,
                          size: 230,
                          onStatTap: (_) => _openAbilitiesSheet(),
                        ),
                      ),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: _SkillTile(
                            icon: LucideIcons.eye,
                            color: CactusColors.statAwareness,
                            label: S.tr(lang, 'stat_awareness'),
                            value: awareness,
                            onTap: _openAbilitiesSheet,
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: _SkillTile(
                            icon: LucideIcons.brain,
                            color: CactusColors.statIntuition,
                            label: S.tr(lang, 'stat_intuition'),
                            value: intuition,
                            onTap: _openAbilitiesSheet,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: _SkillTile(
                            icon: LucideIcons.zap,
                            color: CactusColors.statSpeed,
                            label: S.tr(lang, 'stat_speed'),
                            value: speed,
                            onTap: _openAbilitiesSheet,
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: _SkillTile(
                            icon: LucideIcons.shieldCheck,
                            color: CactusColors.statResilience,
                            label: S.tr(lang, 'stat_resilience'),
                            value: resilience,
                            onTap: _openAbilitiesSheet,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    _MenuRow(
                      icon: LucideIcons.sparkles,
                      title: S.tr(lang, 'perks_title'),
                      subtitle:
                          '$unlockedPerksCount / ${allPerks.isEmpty ? 16 : allPerks.length} ${S.tr(lang, 'unlocked_label').toLowerCase()}',
                      onTap: _openAbilitiesSheet,
                    ),

                    const SizedBox(height: 26),
                    if (hof) ...[
                      _MenuRow(
                        icon: LucideIcons.award,
                        title: S.tr(lang, 'hof_certificate_title'),
                        subtitle: certId.isEmpty ? 'CACTUS-HOF' : certId,
                        onTap: () => _openCertificateSheet(
                          lang: lang,
                          name: displayName,
                          certId: certId.isEmpty ? 'CACTUS-HOF' : certId,
                          reputation: reputation,
                          awareness: awareness,
                          intuition: intuition,
                          speed: speed,
                          resilience: resilience,
                        ),
                      ),
                    ],
                    _MenuRow(
                      icon: LucideIcons.trophy,
                      title: S.tr(lang, 'achievements_header'),
                      subtitle: S.tr(lang, 'trophies_cabinet_sub'),
                      onTap: () => Navigator.of(context).push(
                        MaterialPageRoute<void>(builder: (_) => const TrophiesCabinetScreen()),
                      ),
                    ),
                    _MenuRow(
                      icon: LucideIcons.archive,
                      title: S.tr(lang, 'case_archive'),
                      subtitle: _history.isEmpty
                          ? S.tr(lang, 'empty_archive_sub')
                          : '${_history.length} ${S.tr(lang, 'cases_count')}',
                      onTap: _openArchiveSheet,
                    ),
                    _MenuRow(
                      icon: LucideIcons.building2,
                      title: S.tr(lang, 'team_analytics_title'),
                      subtitle: S.tr(lang, 'team_analytics_sub'),
                      onTap: () => _openTeamAnalyticsSheet(lang),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }
}

class _StatTile extends StatelessWidget {
  final IconData icon;
  final Color? iconColor;
  final String value;
  final String? suffix;
  final String label;

  const _StatTile({
    required this.icon,
    this.iconColor,
    required this.value,
    this.suffix,
    required this.label,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: pal.surface1,
        borderRadius: BorderRadius.circular(22),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 38,
            height: 38,
            decoration: BoxDecoration(color: pal.surface2, shape: BoxShape.circle),
            child: Icon(icon, size: 18, color: iconColor ?? pal.accentInk),
          ),
          const SizedBox(height: 14),
          Text.rich(
            TextSpan(
              children: [
                TextSpan(text: value),
                if (suffix != null)
                  TextSpan(
                    text: suffix,
                    style: TextStyle(fontSize: 14, fontWeight: FontWeight.w500, color: pal.inkMuted),
                  ),
              ],
            ),
            style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w800, letterSpacing: -0.4),
          ),
          const SizedBox(height: 2),
          Text(label, style: TextStyle(fontSize: 13, color: pal.inkSecondary)),
        ],
      ),
    );
  }
}

class _SkillTile extends StatelessWidget {
  final IconData icon;
  final Color color;
  final String label;
  final int value; // 0..50
  final VoidCallback onTap;

  const _SkillTile({
    required this.icon,
    required this.color,
    required this.label,
    required this.value,
    required this.onTap,
  });

  static const max = 50;

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CactusPressable(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.fromLTRB(14, 14, 14, 16),
        decoration: BoxDecoration(
          color: pal.surface1,
          borderRadius: BorderRadius.circular(22),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  width: 34,
                  height: 34,
                  decoration: BoxDecoration(
                    color: color.withValues(alpha: 0.16),
                    shape: BoxShape.circle,
                  ),
                  child: Icon(icon, size: 17, color: color),
                ),
                const Spacer(),
                Text.rich(
                  TextSpan(
                    children: [
                      TextSpan(
                        text: '$value',
                        style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800),
                      ),
                      TextSpan(
                        text: '/$max',
                        style: TextStyle(fontSize: 12, color: pal.inkMuted),
                      ),
                    ],
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Text(
              label,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: TextStyle(fontSize: 13.5, color: pal.inkSecondary),
            ),
            const SizedBox(height: 8),
            ClipRRect(
              borderRadius: BorderRadius.circular(99),
              child: LinearProgressIndicator(
                value: (value / max).clamp(0.0, 1.0),
                minHeight: 6,
                backgroundColor: pal.surface2,
                color: color,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _MenuRow extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback onTap;

  const _MenuRow({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: CactusPressable(
        onTap: onTap,
        child: Container(
          padding: const EdgeInsets.fromLTRB(14, 14, 14, 14),
          decoration: BoxDecoration(
            color: pal.surface1,
            borderRadius: BorderRadius.circular(22),
          ),
          child: Row(
            children: [
              Container(
                width: 44,
                height: 44,
                decoration: BoxDecoration(color: pal.surface2, shape: BoxShape.circle),
                child: Icon(icon, size: 19, color: pal.accentInk),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(title, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600)),
                    const SizedBox(height: 2),
                    Text(
                      subtitle,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(fontSize: 12.5, color: pal.inkSecondary),
                    ),
                  ],
                ),
              ),
              Icon(LucideIcons.chevronRight, size: 18, color: pal.inkMuted),
            ],
          ),
        ),
      ),
    );
  }
}

class _MiniStatPill extends StatelessWidget {
  final String label;
  final String value;
  final Color color;
  const _MiniStatPill({required this.label, required this.value, required this.color});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: color.withValues(alpha: 0.35)),
      ),
      child: Column(
        children: [
          Text(value, style: TextStyle(fontSize: 16, fontWeight: FontWeight.w900, color: color)),
          const SizedBox(height: 2),
          Text(label, maxLines: 1, overflow: TextOverflow.ellipsis, style: TextStyle(fontSize: 11, fontWeight: FontWeight.w700, color: pal.inkMuted)),
        ],
      ),
    );
  }
}
