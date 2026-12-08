import 'dart:math' as math;
import 'dart:typed_data';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:share_plus/share_plus.dart';
import '../../core/audio/sound_fx.dart';
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_vectors.dart';
import '../../core/widgets/cactus_widgets.dart';

class TrophiesCabinetScreen extends ConsumerStatefulWidget {
  const TrophiesCabinetScreen({super.key});

  @override
  ConsumerState<TrophiesCabinetScreen> createState() =>
      _TrophiesCabinetScreenState();
}

class _TrophiesCabinetScreenState
    extends ConsumerState<TrophiesCabinetScreen> {
  List<Map<String, dynamic>> _items = [];
  int _unlockedCount = 0;
  bool _loading = true;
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
    setState(() => _loading = true);
    try {
      final (unlocked, items) =
          await ref.read(rankingsRepositoryProvider).fetchAchievements(lang);
      if (mounted) {
        setState(() {
          _unlockedCount = unlocked;
          _items = items;
          _loading = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _openShareSheet(Map<String, dynamic> ach) {
    final boundaryKey = GlobalKey();
    final lang = ref.read(localeProvider);
    final username =
        (ref.read(authProvider).user?['display_name'] ?? 'Detective').toString();

    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (ctx) {
        final pal = CactusPalette.of(ctx);
        return Container(
          padding: const EdgeInsets.fromLTRB(20, 14, 20, 26),
          decoration: BoxDecoration(
            color: pal.surface1,
            borderRadius: const BorderRadius.vertical(top: Radius.circular(28)),
            border: Border.all(color: pal.border),
          ),
          child: SafeArea(
            top: false,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Center(
                  child: Container(
                    width: 38,
                    height: 4,
                    decoration: BoxDecoration(
                      color: pal.border,
                      borderRadius: BorderRadius.circular(99),
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                RepaintBoundary(
                  key: boundaryKey,
                  child: _ShareableTrophyCard(
                    ach: ach,
                    username: username,
                    lang: lang,
                  ),
                ),
                const SizedBox(height: 16),
                CactusButton(
                  label: S.tr(lang, 'share'),
                  icon: LucideIcons.share2,
                  onPressed: () async {
                    try {
                      final boundary = boundaryKey.currentContext
                          ?.findRenderObject() as RenderRepaintBoundary?;
                      if (boundary != null) {
                        final image = await boundary.toImage(pixelRatio: 2.5);
                        final byteData = await image.toByteData(
                          format: ui.ImageByteFormat.png,
                        );
                        if (byteData != null) {
                          final Uint8List pngBytes =
                              byteData.buffer.asUint8List();
                          await SharePlus.instance.share(
                            ShareParams(
                              text:
                                  'Cactus: ${ach['name']}',
                              files: [
                                XFile.fromData(
                                  pngBytes,
                                  mimeType: 'image/png',
                                  name: 'cactus_${ach['code']}.png',
                                ),
                              ],
                            ),
                          );
                          return;
                        }
                      }
                    } catch (_) {}
                    await SharePlus.instance.share(
                      ShareParams(
                        text: 'Cactus: ${ach['name']}',
                      ),
                    );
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
    // Opened as its own route (from Home and Profile), so it needs its own Scaffold.
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 640),
            child: Column(
              children: [
                Padding(
                  padding: const EdgeInsets.fromLTRB(16, 10, 16, 12),
                  child: Row(
                    children: [
                      CactusCircleButton(
                        icon: LucideIcons.arrowLeft,
                        onTap: () => Navigator.of(context).maybePop(),
                      ),
                      Expanded(
                        child: Text(
                          S.tr(lang, 'achievements_header'),
                          textAlign: TextAlign.center,
                          style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
                        ),
                      ),
                      const SizedBox(width: 44),
                    ],
                  ),
                ),
                Expanded(child: _buildBody(context, lang)),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildBody(BuildContext context, String lang) {
    final pal = CactusPalette.of(context);

    if (_loading) {
      return const Center(
        child: CircularProgressIndicator(color: CactusColors.lime),
      );
    }

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
      children: [
        CactusCard(
          glowLime: true,
          padding: const EdgeInsets.fromLTRB(18, 16, 16, 16),
          child: Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      S.tr(lang, 'tab_trophies'),
                      style: TextStyle(
                        fontSize: 13,
                        color: pal.accentInk,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      '$_unlockedCount / ${_items.length} ${S.tr(lang, 'unlocked_label')}',
                      style: const TextStyle(
                        fontSize: 22,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ],
                ),
              ),
              const CactusTrophyVector(size: 58),
            ],
          ),
        ),
        const SizedBox(height: 12),
        ..._items.map((ach) {
          final unlocked = ach['unlocked'] == true;
          final rarity = ach['rarity'].toString();
          final rawRCol = CactusColors.rarityColor(rarity);
          final rColor = (!pal.isDark && rawRCol == CactusColors.lime)
              ? CactusColors.limeDeepInk
              : rawRCol;

          return Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: CactusCard(
              borderColor: unlocked ? rColor.withValues(alpha: 0.55) : null,
              padding: const EdgeInsets.all(16),
              onTap: unlocked ? () => _openShareSheet(ach) : null,
              child: Opacity(
                opacity: unlocked ? 1.0 : 0.62,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Container(
                          width: 44,
                          height: 44,
                          alignment: Alignment.center,
                          decoration: BoxDecoration(
                            color: rColor.withValues(alpha: 0.14),
                            borderRadius: BorderRadius.circular(14),
                          ),
                          child: Icon(
                            unlocked ? LucideIcons.award : LucideIcons.lock,
                            size: 20,
                            color: rColor,
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Row(
                                children: [
                                  Flexible(
                                    child: Text(
                                      ach['name'].toString(),
                                      maxLines: 1,
                                      overflow: TextOverflow.ellipsis,
                                      style: const TextStyle(
                                        fontWeight: FontWeight.w800,
                                        fontSize: 15,
                                      ),
                                    ),
                                  ),
                                  const SizedBox(width: 8),
                                  Container(
                                    padding: const EdgeInsets.symmetric(
                                      horizontal: 7,
                                      vertical: 2,
                                    ),
                                    decoration: BoxDecoration(
                                      color: rColor.withValues(alpha: 0.14),
                                      borderRadius: BorderRadius.circular(99),
                                    ),
                                    child: Text(
                                      S.rarityLabel(lang, rarity),
                                      style: TextStyle(
                                        fontSize: 10,
                                        fontWeight: FontWeight.w800,
                                        color: rColor,
                                      ),
                                    ),
                                  ),
                                ],
                              ),
                              const SizedBox(height: 3),
                              Text(
                                ach['trigger'].toString(),
                                maxLines: 2,
                                overflow: TextOverflow.ellipsis,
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
                    const SizedBox(height: 12),
                    // The player's own progress toward this trophy (older servers: global rate).
                    Builder(builder: (_) {
                      final target = (ach['progress_target'] as num?)?.toInt();
                      final current = (ach['progress_current'] as num?)?.toInt() ?? 0;
                      final globalPct = (ach['global_pct'] as num?)?.toDouble() ?? 0;
                      final value = target != null && target > 0
                          ? (unlocked ? 1.0 : current / target)
                          : globalPct / 100.0;
                      return Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              Expanded(
                                child: ClipRRect(
                                  borderRadius: BorderRadius.circular(99),
                                  child: LinearProgressIndicator(
                                    minHeight: 6,
                                    value: value.clamp(0.02, 1.0),
                                    backgroundColor: pal.surface2,
                                    valueColor: AlwaysStoppedAnimation(rColor),
                                  ),
                                ),
                              ),
                              const SizedBox(width: 10),
                              Text(
                                target != null
                                    ? (unlocked
                                        ? S.tr(lang, 'ach_done')
                                        : '$current / $target')
                                    : _ownersLine(ach, lang),
                                style: CactusTheme.mono(size: 11, color: rColor),
                              ),
                            ],
                          ),
                          if (target != null) ...[
                            const SizedBox(height: 4),
                            Text(
                              _ownersLine(ach, lang),
                              style: CactusTheme.mono(size: 10, color: pal.inkSecondary),
                            ),
                          ],
                        ],
                      );
                    }),
                    if (ach['code'] == 'unbreakable' && unlocked) ...[
                      const SizedBox(height: 10),
                      Wrap(
                        spacing: 4,
                        runSpacing: 4,
                        children: List.generate(
                          30,
                          (i) => Container(
                            width: 14,
                            height: 14,
                            decoration: BoxDecoration(
                              color: rColor.withValues(alpha: 0.85),
                              borderRadius: BorderRadius.circular(3),
                            ),
                            child: const Icon(Icons.check, size: 9, color: Colors.white),
                          ),
                        ),
                      ),
                    ],
                  ],
                ),
              ),
            ),
          );
        }),
      ],
    );
  }
}

class _ShareableTrophyCard extends StatelessWidget {
  final Map<String, dynamic> ach;
  final String username;
  final String lang;

  const _ShareableTrophyCard({
    required this.ach,
    required this.username,
    required this.lang,
  });

  @override
  Widget build(BuildContext context) {
    final rarity = ach['rarity'].toString();
    final rColor = CactusColors.rarityColor(rarity);

    return Container(
      padding: const EdgeInsets.all(22),
      decoration: BoxDecoration(
        color: CactusColors.darkCanvas,
        borderRadius: BorderRadius.circular(24),
        border: Border.all(color: rColor, width: 1.8),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const CactusBrandMark(size: 22),
                  const SizedBox(width: 7),
                  Text(
                    'CACTUS',
                    style: CactusTheme.mono(
                      size: 12,
                      weight: FontWeight.w800,
                      color: CactusColors.lime,
                    ),
                  ),
                ],
              ),
              Text(
                S.rarityLabel(lang, rarity),
                style: TextStyle(
                  fontSize: 11.5,
                  fontWeight: FontWeight.w800,
                  color: rColor,
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              CactusTrophyVector(size: 62, accent: rColor),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      ach['name'].toString(),
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 20,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      ach['story'].toString(),
                      style: const TextStyle(
                        color: CactusColors.darkInkSecondary,
                        fontSize: 12.5,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                '@${username.toLowerCase()}',
                style: CactusTheme.mono(size: 11.5, color: Colors.white70),
              ),
              Text(
                _ownersLine(ach, lang),
                style: CactusTheme.mono(
                  size: 11.5,
                  weight: FontWeight.w800,
                  color: rColor,
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

/// Global Achievement Unlock Overlay (+ City Skyline Fireworks for Legendary/Mythic).
class TrophyUnlockOverlay extends ConsumerStatefulWidget {
  const TrophyUnlockOverlay({super.key});

  @override
  ConsumerState<TrophyUnlockOverlay> createState() => _TrophyUnlockOverlayState();
}

class _TrophyUnlockOverlayState extends ConsumerState<TrophyUnlockOverlay> {
  Object? _lastSounded;

  // unlock sound tuned to rarity (bigger fanfare for epic and above).
  void _playOnce(Map<String, dynamic> item, String rarity) {
    if (identical(_lastSounded, item)) return;
    _lastSounded = item;
    SoundFx.play(ref, SoundFx.forRarity(rarity));
  }

  @override
  Widget build(BuildContext context) {
    final queue = ref.watch(unlockedTrophyQueueProvider);
    if (queue.isEmpty) return const SizedBox.shrink();

    final item = queue.first;
    final lang = ref.watch(localeProvider);
    final rarity = (item['rarity'] ?? 'common').toString();
    final rColor = CactusColors.rarityColor(rarity);
    final isCinematic = rarity == 'legendary' || rarity == 'mythic';
    final loc = Map<String, dynamic>.from(
      ((item['translations'] as Map?)?[lang] as Map?) ??
          ((item['translations'] as Map?)?['en'] as Map?) ??
          ((item['translations'] as Map?)?['uz'] as Map?) ??
          {},
    );
    final globalPct = (item['global_pct'] as num?)?.toDouble();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) _playOnce(item, rarity);
    });

    return Material(
      color: Colors.black.withValues(alpha: 0.82),
      child: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 420),
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (isCinematic)
                    Container(
                      height: 110,
                      width: double.infinity,
                      margin: const EdgeInsets.only(bottom: 12),
                      decoration: BoxDecoration(
                        color: CactusColors.darkCanvas,
                        borderRadius: BorderRadius.circular(20),
                        border: Border.all(color: rColor),
                      ),
                      child: ClipRRect(
                        borderRadius: BorderRadius.circular(19),
                        child: Stack(
                          children: [
                            Positioned.fill(
                              child: CustomPaint(
                                painter: _CitySkylinePainter(accent: rColor),
                              ),
                            ),
                            // News ticker across the bottom of the skyline
                            Positioned(
                              left: 0,
                              right: 0,
                              bottom: 0,
                              child: Container(
                                height: 22,
                                color: Colors.black.withValues(alpha: 0.65),
                                child: ClipRect(
                                  child: OverflowBox(
                                    maxWidth: double.infinity,
                                    alignment: Alignment.centerLeft,
                                    child: Text(
                                      S.tr(
                                        lang,
                                        rarity == 'mythic'
                                            ? 'ticker_hall_of_fame'
                                            : 'ticker_legendary',
                                      ),
                                      maxLines: 1,
                                      softWrap: false,
                                      style: TextStyle(
                                        color: rColor,
                                        fontSize: 11.5,
                                        fontWeight: FontWeight.w800,
                                        letterSpacing: 0.4,
                                      ),
                                    )
                                        .animate(onPlay: (c) => c.repeat())
                                        .moveX(
                                          begin: 380,
                                          end: -520,
                                          duration: 7.seconds,
                                        ),
                                  ),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                  Container(
                    padding: const EdgeInsets.all(24),
                    decoration: BoxDecoration(
                      color: CactusColors.darkSurface1,
                      borderRadius: BorderRadius.circular(26),
                      border: Border.all(color: rColor, width: 1.8),
                    ),
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        CactusTrophyVector(size: 74, accent: rColor),
                        const SizedBox(height: 12),
                        Text(
                          S.rarityLabel(lang, rarity),
                          style: TextStyle(
                            fontSize: 12,
                            fontWeight: FontWeight.w800,
                            color: rColor,
                          ),
                        ),
                        const SizedBox(height: 6),
                        Text(
                          (loc['name'] ?? item['code']).toString(),
                          textAlign: TextAlign.center,
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 22,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                        const SizedBox(height: 8),
                        Text(
                          (loc['story'] ?? '').toString(),
                          textAlign: TextAlign.center,
                          style: const TextStyle(
                            color: CactusColors.darkInkSecondary,
                            fontSize: 13,
                          ),
                        ),
                        if ((loc['trigger'] ?? '').toString().isNotEmpty) ...[
                          const SizedBox(height: 8),
                          Text(
                            loc['trigger'].toString(),
                            textAlign: TextAlign.center,
                            style: const TextStyle(
                              color: CactusColors.darkInkMuted,
                              fontSize: 12,
                              fontStyle: FontStyle.italic,
                            ),
                          ),
                        ],
                        if (globalPct != null) ...[
                          const SizedBox(height: 10),
                          Text(
                            _ownersLine(Map<String, dynamic>.from(item), lang),
                            textAlign: TextAlign.center,
                            style: TextStyle(
                              color: rColor,
                              fontSize: 12.5,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                        ],
                        const SizedBox(height: 18),
                        CactusButton(
                          label: S.tr(lang, 'close'),
                          onPressed: () => ref
                              .read(unlockedTrophyQueueProvider.notifier)
                              .dismissFirst(),
                        ),
                      ],
                    ),
                  ).animate().scale(
                        begin: const Offset(0.9, 0.9),
                        end: const Offset(1, 1),
                        duration: 280.ms,
                        curve: Curves.easeOutBack,
                      ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class _CitySkylinePainter extends CustomPainter {
  final Color accent;
  _CitySkylinePainter({required this.accent});

  @override
  void paint(Canvas canvas, Size size) {
    final bPaint = Paint()..color = CactusColors.darkSurface2;
    final widths = [28.0, 36.0, 24.0, 42.0, 32.0, 38.0, 30.0, 44.0, 28.0];
    final heights = [42.0, 68.0, 48.0, 82.0, 56.0, 74.0, 44.0, 64.0, 50.0];
    double x = 12;
    for (int i = 0; i < widths.length && x < size.width; i++) {
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(x, size.height - heights[i], widths[i], heights[i]),
          const Radius.circular(4),
        ),
        bPaint,
      );
      x += widths[i] + 6;
    }
    for (final center in [
      Offset(size.width * 0.28, 28),
      Offset(size.width * 0.72, 24),
    ]) {
      for (int k = 0; k < 10; k++) {
        final angle = (k / 10) * 2 * math.pi;
        canvas.drawLine(
          center,
          Offset(
            center.dx + math.cos(angle) * 16,
            center.dy + math.sin(angle) * 16,
          ),
          Paint()
            ..color = accent
            ..strokeWidth = 2.0
            ..strokeCap = StrokeCap.round,
        );
      }
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}


/// "12.5% of players have it" from real counts, or "nobody has it yet".
String _ownersLine(Map<String, dynamic> ach, String lang) {
  final pct = (ach['global_pct'] as num?)?.toDouble() ?? 0;
  final owners = (ach['earners_count'] as num?)?.toInt();
  if ((owners ?? 1) == 0 || pct <= 0) return S.tr(lang, 'ach_nobody_yet');
  final shown = pct >= 10 ? pct.toStringAsFixed(0) : pct.toStringAsFixed(1);
  return S.tr(lang, 'ach_pct_players').replaceAll('{pct}', shown);
}
