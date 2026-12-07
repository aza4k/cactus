import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:intl/intl.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../../features/auth/auth_form_screen.dart';
import '../config/app_env.dart';
import '../l10n/strings.dart';
import '../state/app_providers.dart';
import '../theme/cactus_theme.dart';
import 'app_tour.dart';
import 'user_avatar.dart';

/// Bento Card supporting both Dark Charcoal (#1A1C20) and Crisp Light (#FFFFFF) surfaces.
class CactusCard extends StatelessWidget {
  final Widget child;
  final EdgeInsetsGeometry padding;
  final Color? accentTopColor;
  final Color? borderColor;
  final Color? backgroundColor;
  final bool glowLime;
  final double radius;
  final VoidCallback? onTap;

  const CactusCard({
    super.key,
    required this.child,
    this.padding = const EdgeInsets.all(18),
    this.accentTopColor,
    this.borderColor,
    this.backgroundColor,
    this.glowLime = false,
    this.radius = 24,
    this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final bg = backgroundColor ?? pal.surface1;

    final cardBody = Container(
      decoration: BoxDecoration(
        color: backgroundColor ?? (glowLime ? pal.accentTint : bg),
        borderRadius: BorderRadius.circular(radius),
        border: borderColor != null
            ? Border.all(color: borderColor!, width: 1)
            : (pal.isDark ? null : Border.all(color: pal.border, width: 1)),
      ),
      clipBehavior: Clip.antiAlias,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        mainAxisSize: MainAxisSize.min,
        children: [
          if (accentTopColor != null) Container(height: 3, color: accentTopColor),
          Padding(padding: padding, child: child),
        ],
      ),
    );

    if (onTap == null) return cardBody;
    return CactusPressable(onTap: onTap!, child: cardBody);
  }
}

/// Tactile press scale (0.978) + user-configurable haptic click.
class CactusPressable extends ConsumerStatefulWidget {
  final Widget child;
  final VoidCallback? onTap;

  const CactusPressable({super.key, required this.child, this.onTap});

  @override
  ConsumerState<CactusPressable> createState() => _CactusPressableState();
}

class _CactusPressableState extends ConsumerState<CactusPressable> {
  bool _pressed = false;

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTapDown: widget.onTap != null ? (_) => setState(() => _pressed = true) : null,
      onTapUp: widget.onTap != null ? (_) => setState(() => _pressed = false) : null,
      onTapCancel: widget.onTap != null ? () => setState(() => _pressed = false) : null,
      onTap: widget.onTap == null
          ? null
          : () {
              if (ref.read(preferencesProvider).hapticsEnabled) {
                HapticFeedback.selectionClick();
              }
              widget.onTap!();
            },
      child: AnimatedScale(
        scale: _pressed ? 0.978 : 1.0,
        duration: const Duration(milliseconds: 90),
        curve: Curves.easeOutQuad,
        child: widget.child,
      ),
    );
  }
}

/// Primary Electric Acid-Lime (#A4F519) Button & Clean Secondary Outlined Button.
class CactusButton extends StatelessWidget {
  final String label;
  final IconData? icon;
  final VoidCallback? onPressed;
  final bool isPrimary;
  final bool isDanger;
  final bool loading;
  final bool compact;

  const CactusButton({
    super.key,
    required this.label,
    this.icon,
    this.onPressed,
    this.isPrimary = true,
    this.isDanger = false,
    this.loading = false,
    this.compact = false,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final disabled = onPressed == null || loading;

    final bg = isDanger
        ? CactusColors.danger
        : (isPrimary ? CactusColors.lime : pal.surface2);
    final fg = isDanger
        ? Colors.white
        : (isPrimary ? const Color(0xFF0E1109) : pal.inkPrimary);

    return CactusPressable(
      onTap: disabled ? null : onPressed,
      child: Opacity(
        opacity: disabled ? 0.48 : 1.0,
        child: Container(
          padding: EdgeInsets.symmetric(
            horizontal: compact ? 16 : 22,
            vertical: compact ? 10.5 : 15.5,
          ),
          decoration: BoxDecoration(
            color: bg,
            borderRadius: BorderRadius.circular(999),
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.center,
            mainAxisSize: compact ? MainAxisSize.min : MainAxisSize.max,
            children: [
              if (loading)
                SizedBox(
                  width: 17,
                  height: 17,
                  child: CircularProgressIndicator(strokeWidth: 2.2, color: fg),
                )
              else if (icon != null) ...[
                Icon(icon, size: compact ? 16 : 18, color: fg),
                const SizedBox(width: 8),
              ],
              if (!loading)
                Flexible(
                  child: Text(
                    label,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      color: fg,
                      fontSize: compact ? 13 : 15,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }
}

/// Top Header Bar (Stage 3 will customize per-tab headers; kept compatible here).
class CactusTopHeader extends ConsumerWidget {
  final VoidCallback? onPlusTap;
  final VoidCallback? onBellTap;
  final bool showSettings;

  const CactusTopHeader({
    super.key,
    this.onPlusTap,
    this.onBellTap,
    this.showSettings = true,
  });

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final auth = ref.watch(authProvider);
    final stats = auth.stats;
    final totalXp = (stats['total_xp'] as num?)?.toInt() ?? 0;
    final formattedXp = NumberFormat('#,##0').format(totalXp);
    final pal = CactusPalette.of(context);

    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 10, 16, 8),
      child: Row(
        children: [
          if (showSettings) ...[
            _HeaderIconBtn(
              icon: LucideIcons.settings,
              onTap: () => showCactusSettingsSheet(context),
            ),
            const SizedBox(width: 10),
          ],
          if (onBellTap != null)
            _HeaderIconBtn(
              icon: LucideIcons.bell,
              showLimeDot: true,
              onTap: onBellTap,
            ),
          const Spacer(),
          Container(
            padding: EdgeInsets.fromLTRB(10, 5, onPlusTap != null ? 5 : 12, 5),
            decoration: BoxDecoration(
              color: pal.surface2,
              borderRadius: BorderRadius.circular(999),
              border: Border.all(color: pal.border, width: 1),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Container(
                  width: 22,
                  height: 22,
                  decoration: BoxDecoration(
                    color: pal.accentSubtle,
                    shape: BoxShape.circle,
                  ),
                  child: Icon(
                    Icons.bolt_rounded,
                    size: 13,
                    color: pal.accentInk,
                  ),
                ),
                const SizedBox(width: 7),
                Text(
                  formattedXp,
                  style: CactusTheme.mono(
                    size: 13.5,
                    weight: FontWeight.w800,
                    color: pal.inkPrimary,
                  ),
                ),
                if (onPlusTap != null) ...[
                  const SizedBox(width: 10),
                  CactusPressable(
                    onTap: onPlusTap,
                    child: Container(
                      width: 28,
                      height: 28,
                      decoration: const BoxDecoration(
                        color: CactusColors.lime,
                        shape: BoxShape.circle,
                      ),
                      child: const Icon(
                        LucideIcons.plus,
                        size: 16,
                        color: Color(0xFF0E1109),
                      ),
                    ),
                  ),
                ],
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _HeaderIconBtn extends StatelessWidget {
  final IconData icon;
  final bool showLimeDot;
  final VoidCallback? onTap;

  const _HeaderIconBtn({
    required this.icon,
    this.showLimeDot = false,
    this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CactusPressable(
      onTap: onTap,
      child: Container(
        width: 40,
        height: 40,
        decoration: BoxDecoration(
          color: pal.surface1,
          shape: BoxShape.circle,
          border: Border.all(color: pal.border, width: 1),
        ),
        child: Stack(
          alignment: Alignment.center,
          children: [
            Icon(icon, size: 19, color: pal.inkPrimary),
            if (showLimeDot)
              Positioned(
                top: 9,
                right: 9,
                child: Container(
                  width: 7,
                  height: 7,
                  decoration: const BoxDecoration(
                    color: CactusColors.lime,
                    shape: BoxShape.circle,
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}

/// 7-Day Horizontal Streak Calendar (`Mon..Sun`), theme-aware for Dark & Light.
class WeeklyStreakStrip extends StatelessWidget {
  final String lang;
  final int currentStreak;

  const WeeklyStreakStrip({
    super.key,
    required this.lang,
    required this.currentStreak,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final now = DateTime.now();
    final today = DateTime(now.year, now.month, now.day);
    final monday = today.subtract(Duration(days: today.weekday - 1));
    final names = S.weekdaysShort(lang);

    return Row(
      children: List.generate(7, (i) {
        final dayDate = monday.add(Duration(days: i));
        final isToday = dayDate == today;
        final daysDiffFromToday = today.difference(dayDate).inDays;
        final isCompleted = currentStreak > 0 &&
            daysDiffFromToday >= 0 &&
            daysDiffFromToday < currentStreak;

        return Expanded(
          child: Padding(
            padding: EdgeInsets.only(right: i == 6 ? 0 : 6),
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 220),
              padding: const EdgeInsets.symmetric(vertical: 11),
              decoration: BoxDecoration(
                color: isToday ? pal.accentTint : pal.surface1,
                borderRadius: BorderRadius.circular(18),
                border: Border.all(
                  color: isToday ? pal.accentInk : pal.border.withValues(alpha: 0.8),
                  width: isToday ? 1.4 : 1,
                ),
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: isToday
                        ? [
                            _dot(pal.inkSecondary.withValues(alpha: 0.55), 4),
                            const SizedBox(width: 3),
                            _dot(pal.inkSecondary.withValues(alpha: 0.55), 4),
                            const SizedBox(width: 3),
                            _dot(pal.accentInk, 4.5),
                          ]
                        : [
                            _dot(
                              isCompleted
                                  ? pal.accentInk
                                  : pal.inkMuted.withValues(alpha: 0.30),
                              4.5,
                            ),
                          ],
                  ),
                  const SizedBox(height: 8),
                  Text(
                    names[i],
                    style: TextStyle(
                      fontSize: 11,
                      fontWeight: FontWeight.w600,
                      color: isToday ? pal.inkPrimary : pal.inkMuted,
                    ),
                  ),
                  const SizedBox(height: 3),
                  Text(
                    '${dayDate.day}',
                    style: CactusTheme.mono(
                      size: 14,
                      weight: FontWeight.w800,
                      color: isToday
                          ? pal.inkPrimary
                          : pal.inkPrimary.withValues(alpha: 0.82),
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      }),
    );
  }

  Widget _dot(Color c, double sz) {
    return Container(
      width: sz,
      height: sz,
      decoration: BoxDecoration(color: c, shape: BoxShape.circle),
    );
  }
}

/// Segmented Reputation Ring with crisp Vector Agent Avatar (zero AI cartoon PNGs).
class SegmentedAvatarRing extends StatelessWidget {
  final String? avatarSeed;
  final String? label;
  final double size;
  final String badgeMetal;
  final bool hasCrown;

  const SegmentedAvatarRing({
    super.key,
    this.avatarSeed,
    this.label,
    this.size = 92,
    this.badgeMetal = 'lime',
    this.hasCrown = false,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final ringColor = badgeMetal == 'lime'
        ? pal.accentInk
        : CactusColors.metalColor(badgeMetal);

    return SizedBox(
      width: size,
      height: size,
      child: Stack(
        alignment: Alignment.center,
        children: [
          CustomPaint(
            size: Size(size, size),
            painter: _SegmentedRingPainter(color: ringColor),
          ),
          UserAvatar(seed: avatarSeed, size: size - 14),
          if (hasCrown)
            Positioned(
              top: 0,
              right: 2,
              child: Container(
                padding: const EdgeInsets.all(4),
                decoration: const BoxDecoration(
                  color: CactusColors.lime,
                  shape: BoxShape.circle,
                ),
                child: const Icon(
                  LucideIcons.crown,
                  size: 12,
                  color: Color(0xFF0D0F0A),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class _SegmentedRingPainter extends CustomPainter {
  final Color color;
  _SegmentedRingPainter({required this.color});

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final r = size.width / 2 - 2.5;
    canvas.drawCircle(
      center,
      r - 2.5,
      Paint()
        ..color = color.withValues(alpha: 0.32)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.4,
    );
    final segPaint = Paint()
      ..color = color
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = 2.6;
    const count = 16;
    const full = 2 * math.pi;
    const step = full / count;
    for (int i = 0; i < count; i++) {
      canvas.drawArc(
        Rect.fromCircle(center: center, radius: r),
        i * step,
        step * 0.62,
        false,
        segPaint,
      );
    }
  }

  @override
  bool shouldRepaint(covariant _SegmentedRingPainter oldDelegate) =>
      oldDelegate.color != color;
}

/// 3-Column Stat Strip with Vertical Hairlines (`70% Aniqlik | 8 Daraja | 76 Kunlar`).
class ThreeColumnStatStrip extends StatelessWidget {
  final IconData icon1;
  final String val1;
  final String label1;
  final IconData icon2;
  final String val2;
  final String label2;
  final IconData icon3;
  final String val3;
  final String label3;

  const ThreeColumnStatStrip({
    super.key,
    required this.icon1,
    required this.val1,
    required this.label1,
    required this.icon2,
    required this.val2,
    required this.label2,
    required this.icon3,
    required this.val3,
    required this.label3,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Row(
      children: [
        Expanded(child: _cell(pal, icon1, val1, label1)),
        Container(width: 1, height: 30, color: pal.border),
        Expanded(child: _cell(pal, icon2, val2, label2)),
        Container(width: 1, height: 30, color: pal.border),
        Expanded(child: _cell(pal, icon3, val3, label3)),
      ],
    );
  }

  Widget _cell(CactusPalette pal, IconData icon, String val, String label) {
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.center,
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 22,
              height: 22,
              decoration: BoxDecoration(
                color: pal.accentSubtle,
                borderRadius: BorderRadius.circular(7),
              ),
              child: Icon(icon, size: 13.5, color: pal.accentInk),
            ),
            const SizedBox(width: 6),
            Text(
              val,
              style: TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.w800,
                color: pal.inkPrimary,
                letterSpacing: -0.3,
              ),
            ),
          ],
        ),
        const SizedBox(height: 4),
        Text(
          label,
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
          style: TextStyle(
            fontSize: 11.5,
            fontWeight: FontWeight.w500,
            color: pal.inkMuted,
          ),
        ),
      ],
    );
  }
}

/// Floating pill bottom navigation: dark rounded dock, darker pill behind the active tab.
class CactusBottomNavBar extends ConsumerWidget {
  final int currentIndex;
  final ValueChanged<int> onSelect;
  final String lang;

  const CactusBottomNavBar({
    super.key,
    required this.currentIndex,
    required this.onSelect,
    required this.lang,
  });

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final pal = CactusPalette.of(context);
    final companion = ref.watch(cactusCompanionProvider);
    final items = <(IconData?, String)>[
      (LucideIcons.folderSearch, S.tr(lang, 'nav_home')),
      (LucideIcons.trophy, S.tr(lang, 'nav_leagues')),
      (null, S.tr(lang, 'nav_pet')),
      (LucideIcons.users, S.tr(lang, 'nav_arena')),
    ];

    final dockColor = pal.isDark ? pal.surface1 : Colors.white;
    const pillColor = CactusColors.lime;
    final idleColor = pal.isDark ? pal.inkSecondary : const Color(0xFF3B4650);

    return SafeArea(
      top: false,
      child: Padding(
        padding: const EdgeInsets.fromLTRB(14, 6, 14, 10),
        child: Container(
          height: 70,
          padding: const EdgeInsets.all(5),
          decoration: BoxDecoration(
            color: dockColor,
            borderRadius: BorderRadius.circular(999),
            boxShadow: [
              BoxShadow(
                color: Colors.black.withValues(alpha: pal.isDark ? 0.35 : 0.10),
                blurRadius: 18,
                offset: const Offset(0, 6),
              ),
            ],
          ),
          child: Row(
            children: List.generate(items.length, (i) {
              final active = i == currentIndex;
              final item = items[i];
              final color = active ? const Color(0xFF10171A) : idleColor;
              return Expanded(
                child: GestureDetector(
                  key: switch (i) {
                    1 => TourKeys.navRankings,
                    2 => TourKeys.navPet,
                    3 => TourKeys.navArena,
                    _ => null,
                  },
                  behavior: HitTestBehavior.opaque,
                  onTap: () {
                    if (ref.read(preferencesProvider).hapticsEnabled) {
                      HapticFeedback.selectionClick();
                    }
                    onSelect(i);
                  },
                  child: AnimatedContainer(
                    duration: const Duration(milliseconds: 200),
                    curve: Curves.easeOutCubic,
                    decoration: BoxDecoration(
                      color: active ? pillColor : Colors.transparent,
                      borderRadius: BorderRadius.circular(999),
                    ),
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        SizedBox(
                          height: 26,
                          child: item.$1 == null
                              ? _MiniCactusTabIcon(
                                  active: active,
                                  energized: companion.petEnergy >= 90,
                                  idleColor: idleColor,
                                )
                              : Icon(item.$1, size: 22, color: color),
                        ),
                        const SizedBox(height: 2),
                        Text(
                          item.$2,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: TextStyle(
                            fontSize: 11,
                            fontWeight: FontWeight.w600,
                            color: color,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              );
            }),
          ),
        ),
      ),
    );
  }
}

class _MiniCactusTabIcon extends StatelessWidget {
  final bool active;
  final bool energized;
  final Color idleColor;

  const _MiniCactusTabIcon({
    required this.active,
    required this.energized,
    required this.idleColor,
  });

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: 28,
      height: 26,
      child: CustomPaint(
        painter: _MiniCactusTabPainter(
          active: active,
          energized: energized,
          idleColor: idleColor,
        ),
      ),
    );
  }
}

class _MiniCactusTabPainter extends CustomPainter {
  final bool active;
  final bool energized;
  final Color idleColor;

  _MiniCactusTabPainter({
    required this.active,
    required this.energized,
    required this.idleColor,
  });

  @override
  void paint(Canvas canvas, Size size) {
    canvas.translate((size.width - 24) / 2, (size.height - 22) / 2);
    const cx = 12.0;
    if (!active) {
      final muted = idleColor;
      canvas.drawOval(
        Rect.fromCenter(center: const Offset(cx, 4.0), width: 4.5, height: 6.2),
        Paint()..color = muted,
      );
      final headRect = RRect.fromRectAndRadius(
        Rect.fromCenter(center: const Offset(cx, 13.8), width: 19.0, height: 13.8),
        const Radius.circular(6.2),
      );
      canvas.drawRRect(headRect, Paint()..color = muted);
      final eyePaint = Paint()
        ..color = const Color(0xFF222A32)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.7
        ..strokeCap = StrokeCap.round;
      for (final dx in [-3.3, 3.3]) {
        final p = Path()
          ..moveTo(cx + dx - 1.7, 14.6)
          ..lineTo(cx + dx, 12.8)
          ..lineTo(cx + dx + 1.7, 14.6);
        canvas.drawPath(p, eyePaint);
      }
      return;
    }

    // Active state: vibrant 3-leaf sprout + pearl helmet + glowing lime eyes
    canvas.drawOval(
      Rect.fromCenter(center: Offset(cx, 3.8), width: 4.5, height: 6.5),
      Paint()..color = const Color(0xFF57C81A),
    );
    canvas.drawOval(
      Rect.fromCenter(center: Offset(cx - 3.6, 5.2), width: 3.6, height: 4.5),
      Paint()..color = const Color(0xFF3EA30D),
    );
    canvas.drawOval(
      Rect.fromCenter(center: Offset(cx + 3.6, 5.2), width: 3.6, height: 4.5),
      Paint()..color = const Color(0xFF3EA30D),
    );

    final headRect = RRect.fromRectAndRadius(
      Rect.fromCenter(center: Offset(cx, 13.8), width: 19.5, height: 14.2),
      const Radius.circular(6.5),
    );
    canvas.drawRRect(headRect, Paint()..color = const Color(0xFFF3F6F9));
    canvas.drawRRect(
      headRect,
      Paint()
        ..color = CactusColors.lime
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.5,
    );

    final visorRect = RRect.fromRectAndRadius(
      Rect.fromCenter(center: Offset(cx, 14.0), width: 14.2, height: 8.6),
      const Radius.circular(4.2),
    );
    canvas.drawRRect(visorRect, Paint()..color = const Color(0xFF132618));

    final eyePaint = Paint()
      ..color = CactusColors.lime
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.6
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;
    for (final dx in [-3.4, 3.4]) {
      final p = Path()
        ..moveTo(cx + dx - 1.8, 14.8)
        ..lineTo(cx + dx, 12.7)
        ..lineTo(cx + dx + 1.8, 14.8);
      canvas.drawPath(p, eyePaint);
    }
  }

  @override
  bool shouldRepaint(covariant _MiniCactusTabPainter old) =>
      old.active != active || old.energized != energized;
}

/// Interactive 4-Point Diamond Stat Radar Chart (0 - 50 scale).
class DiamondRadarChart extends StatelessWidget {
  final int awareness;
  final int intuition;
  final int speed;
  final int resilience;
  final String lang;
  final double size;
  final ValueChanged<String>? onStatTap;

  const DiamondRadarChart({
    super.key,
    required this.awareness,
    required this.intuition,
    required this.speed,
    required this.resilience,
    this.lang = 'ru',
    this.size = 166,
    this.onStatTap,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    const eyeCol = CactusColors.statAwareness;

    return SizedBox(
      width: size,
      height: size,
      child: Stack(
        alignment: Alignment.center,
        children: [
          CustomPaint(
            size: Size(size - 38, size - 38),
            painter: _DiamondRadarPainter(
              awareness: awareness.clamp(0, 50),
              intuition: intuition.clamp(0, 50),
              speed: speed.clamp(0, 50),
              resilience: resilience.clamp(0, 50),
              gridColor: pal.border,
              strokeColor: pal.accentInk,
            ),
          ),
          Positioned(
            top: 0,
            child: _VertexBadge(
              label: S.tr(lang, 'stat_eye_short'),
              val: awareness,
              color: eyeCol,
              onTap: () => onStatTap?.call('awareness'),
            ),
          ),
          Positioned(
            right: 0,
            child: _VertexBadge(
              label: S.tr(lang, 'stat_bolt_short'),
              val: speed,
              color: CactusColors.statSpeed,
              onTap: () => onStatTap?.call('speed'),
            ),
          ),
          Positioned(
            bottom: 0,
            child: _VertexBadge(
              label: S.tr(lang, 'stat_shield_short'),
              val: resilience,
              color: CactusColors.statResilience,
              onTap: () => onStatTap?.call('resilience'),
            ),
          ),
          Positioned(
            left: 0,
            child: _VertexBadge(
              label: S.tr(lang, 'stat_brain_short'),
              val: intuition,
              color: CactusColors.statIntuition,
              onTap: () => onStatTap?.call('intuition'),
            ),
          ),
        ],
      ),
    );
  }
}

class _VertexBadge extends StatelessWidget {
  final String label;
  final int val;
  final Color color;
  final VoidCallback onTap;

  const _VertexBadge({
    required this.label,
    required this.val,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2.5),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.14),
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: color.withValues(alpha: 0.45), width: 1),
        ),
        child: Text(
          '$label $val',
          style: CactusTheme.mono(size: 9.5, weight: FontWeight.w800, color: color),
        ),
      ),
    );
  }
}

class _DiamondRadarPainter extends CustomPainter {
  final int awareness;
  final int intuition;
  final int speed;
  final int resilience;
  final Color gridColor;
  final Color strokeColor;

  _DiamondRadarPainter({
    required this.awareness,
    required this.intuition,
    required this.speed,
    required this.resilience,
    required this.gridColor,
    required this.strokeColor,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final maxR = math.min(size.width, size.height) / 2 - 5;

    final gridPaint = Paint()
      ..color = gridColor
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1;

    for (final step in [0.33, 0.66, 1.0]) {
      final r = maxR * step;
      final path = Path()
        ..moveTo(center.dx, center.dy - r)
        ..lineTo(center.dx + r, center.dy)
        ..lineTo(center.dx, center.dy + r)
        ..lineTo(center.dx - r, center.dy)
        ..close();
      canvas.drawPath(path, gridPaint);
    }

    canvas.drawLine(
      Offset(center.dx, center.dy - maxR),
      Offset(center.dx, center.dy + maxR),
      gridPaint,
    );
    canvas.drawLine(
      Offset(center.dx - maxR, center.dy),
      Offset(center.dx + maxR, center.dy),
      gridPaint,
    );

    Offset pt(int v, double dx, double dy) {
      final ratio = (v.clamp(4, 50)) / 50.0;
      return Offset(center.dx + dx * maxR * ratio, center.dy + dy * maxR * ratio);
    }

    final pTop = pt(awareness, 0, -1);
    final pRight = pt(speed, 1, 0);
    final pBottom = pt(resilience, 0, 1);
    final pLeft = pt(intuition, -1, 0);

    final poly = Path()
      ..moveTo(pTop.dx, pTop.dy)
      ..lineTo(pRight.dx, pRight.dy)
      ..lineTo(pBottom.dx, pBottom.dy)
      ..lineTo(pLeft.dx, pLeft.dy)
      ..close();

    canvas.drawPath(
      poly,
      Paint()
        ..color = CactusColors.lime.withValues(alpha: 0.22)
        ..style = PaintingStyle.fill,
    );
    canvas.drawPath(
      poly,
      Paint()
        ..color = strokeColor
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2,
    );

    for (final entry in [
      (pTop, CactusColors.statAwareness),
      (pRight, CactusColors.statSpeed),
      (pBottom, CactusColors.statResilience),
      (pLeft, CactusColors.statIntuition),
    ]) {
      canvas.drawCircle(entry.$1, 3.5, Paint()..color = entry.$2);
    }
  }

  @override
  bool shouldRepaint(covariant _DiamondRadarPainter old) =>
      old.awareness != awareness ||
      old.intuition != intuition ||
      old.speed != speed ||
      old.resilience != resilience ||
      old.strokeColor != strokeColor;
}

/// Reputation Ring Emblem (0 - 100).
class ReputationEmblem extends StatelessWidget {
  final int score;
  final String badgeMetal;
  final double size;

  const ReputationEmblem({
    super.key,
    required this.score,
    required this.badgeMetal,
    this.size = 56,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final rawCol = CactusColors.metalColor(badgeMetal);
    final color = (!pal.isDark && rawCol == CactusColors.lime)
        ? CactusColors.limeDeepInk
        : rawCol;
    final isCrown = badgeMetal == 'crown' || score >= 100;
    return SizedBox(
      width: size,
      height: size,
      child: CustomPaint(
        painter: _ReputationRingPainter(score: score, color: color, isCrown: isCrown),
        child: Center(
          child: Text(
            '$score',
            style: CactusTheme.mono(
              size: size * 0.29,
              weight: FontWeight.w800,
              color: color,
            ),
          ),
        ),
      ),
    );
  }
}

class _ReputationRingPainter extends CustomPainter {
  final int score;
  final Color color;
  final bool isCrown;

  _ReputationRingPainter({
    required this.score,
    required this.color,
    required this.isCrown,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = (Offset.zero & size).center;
    final r = size.width / 2 - 4;

    canvas.drawCircle(
      center,
      r,
      Paint()
        ..color = color.withValues(alpha: 0.16)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 4.5,
    );

    final sweep = (score.clamp(0, 100) / 100.0) * 2 * math.pi;
    canvas.drawArc(
      Rect.fromCircle(center: center, radius: r),
      -math.pi / 2,
      sweep,
      false,
      Paint()
        ..color = color
        ..style = PaintingStyle.stroke
        ..strokeCap = StrokeCap.round
        ..strokeWidth = isCrown ? 5.5 : 4.5,
    );
  }

  @override
  bool shouldRepaint(covariant _ReputationRingPainter old) =>
      old.score != score || old.color != color;
}

/// Resilience Lv.10 Perk: Highlights urgency/coercion words cleanly.
class CoercionHighlightedText extends StatelessWidget {
  final String text;
  final bool highlightEnabled;
  final TextStyle? style;

  const CoercionHighlightedText({
    super.key,
    required this.text,
    required this.highlightEnabled,
    this.style,
  });

  static final _urgencyRegex = RegExp(
    r'(hoziroq|darhol|bloklanadi|30 daqiqa|40 soniya|3 daqiqa|jarima|haydalasiz|muzlab|немедленно|срочно|прямо сейчас|заблокирован|штраф|уволены|30 минут|40 секунд|immediately|right now|suspended|30 minutes|40 seconds|frozen|terminated)',
    caseSensitive: false,
  );

  @override
  Widget build(BuildContext context) {
    final baseStyle = style ?? Theme.of(context).textTheme.bodyMedium!;
    if (!highlightEnabled) return Text(text, style: baseStyle);

    final spans = <InlineSpan>[];
    int lastEnd = 0;
    for (final match in _urgencyRegex.allMatches(text)) {
      if (match.start > lastEnd) {
        spans.add(TextSpan(text: text.substring(lastEnd, match.start)));
      }
      spans.add(
        TextSpan(
          text: match.group(0),
          style: baseStyle.copyWith(
            color: CactusColors.danger,
            fontWeight: FontWeight.w800,
            decoration: TextDecoration.underline,
            decorationColor: CactusColors.danger,
            decorationThickness: 2,
          ),
        ),
      );
      lastEnd = match.end;
    }
    if (lastEnd < text.length) {
      spans.add(TextSpan(text: text.substring(lastEnd)));
    }
    return RichText(text: TextSpan(style: baseStyle, children: spans));
  }
}

/// Commercial Production Settings Screen / Sheet.
/// Contains Account/Profile, Appearance (Dark/Light), Language, Sound/Haptics, Privacy, and Logout.
/// Zero developer IP addresses, server URLs, or API keys.
Future<void> showCactusSettingsSheet(BuildContext context, {VoidCallback? onReplayTour}) async {
  await Navigator.of(context).push(
    MaterialPageRoute<void>(builder: (_) => CactusSettingsScreen(onReplayTour: onReplayTour)),
  );
}

class CactusSettingsScreen extends ConsumerStatefulWidget {
  /// Closes Settings and replays the first-run tour on Home.
  final VoidCallback? onReplayTour;

  const CactusSettingsScreen({super.key, this.onReplayTour});

  @override
  ConsumerState<CactusSettingsScreen> createState() => _CactusSettingsScreenState();
}

class _CactusSettingsScreenState extends ConsumerState<CactusSettingsScreen> {
  late final TextEditingController _nameCtrl;
  final TextEditingController _orgCtrl = TextEditingController();
  bool _privateProfile = false;
  bool _saving = false;

  @override
  void initState() {
    super.initState();
    final u = ref.read(authProvider).user ?? {};
    _nameCtrl = TextEditingController(
      text: (u['display_name'] ?? u['username'] ?? '').toString(),
    );
    _privateProfile = u['is_private_profile'] == true;
  }

  @override
  void dispose() {
    _nameCtrl.dispose();
    _orgCtrl.dispose();
    super.dispose();
  }

  Future<void> _saveProfile() async {
    setState(() => _saving = true);
    final lang = ref.read(localeProvider);
    final theme = ref.read(themeModeProvider);
    final ok = await ref.read(authProvider.notifier).updateProfile(
          displayName: _nameCtrl.text,
          inviteCode: _orgCtrl.text,
          isPrivateProfile: _privateProfile,
          language: lang,
          themePreference: theme == ThemeMode.light ? 'light' : 'dark',
        );
    if (!mounted) return;
    setState(() => _saving = false);
    if (ok) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          duration: const Duration(milliseconds: 1400),
          backgroundColor: CactusPalette.of(context).accentTint,
          content: Text(
            '✓ ${S.tr(lang, 'saved')}',
            style: TextStyle(
              color: CactusPalette.of(context).accentInk,
              fontWeight: FontWeight.w700,
            ),
          ),
        ),
      );
    }
  }

  Future<void> _confirmLogout(String lang) async {
    final pal = CactusPalette.of(context);
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        backgroundColor: pal.surface1,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(22),
          side: BorderSide(color: pal.border),
        ),
        title: Text(
          S.tr(lang, 'logout'),
          style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 18),
        ),
        content: Text(S.tr(lang, 'logout_confirm')),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: Text(
              S.tr(lang, 'cancel'),
              style: TextStyle(color: pal.inkSecondary, fontWeight: FontWeight.w700),
            ),
          ),
          TextButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: Text(
              S.tr(lang, 'logout'),
              style: const TextStyle(
                color: CactusColors.danger,
                fontWeight: FontWeight.w800,
              ),
            ),
          ),
        ],
      ),
    );
    if (confirmed == true && mounted) {
      Navigator.of(context).popUntil((r) => r.isFirst);
      await ref.read(authProvider.notifier).logout();
    }
  }

  /// Google Play: in-app account deletion. Guests confirm only; registered users
  /// re-enter their password.
  Future<void> _confirmDeleteAccount(String lang) async {
    final pal = CactusPalette.of(context);
    final me = ref.read(authProvider).user;
    // Guests and Google-only accounts have no password to type.
    final isGuest = me?['is_guest'] == true || me?['has_password'] == false;
    final pwdCtrl = TextEditingController();
    String? error;
    bool busy = false;

    final deleted = await showDialog<bool>(
      context: context,
      barrierDismissible: false,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialog) => AlertDialog(
          backgroundColor: pal.surface1,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(22),
            side: BorderSide(color: pal.border),
          ),
          title: Text(
            S.tr(lang, 'delete_account'),
            style: const TextStyle(
              fontWeight: FontWeight.w800,
              fontSize: 18,
              color: CactusColors.danger,
            ),
          ),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(S.tr(lang, 'delete_account_warning')),
              if (!isGuest) ...[
                const SizedBox(height: 14),
                TextField(
                  controller: pwdCtrl,
                  obscureText: true,
                  decoration: InputDecoration(
                    labelText: S.tr(lang, 'delete_account_password'),
                  ),
                ),
              ],
              if (error != null) ...[
                const SizedBox(height: 10),
                Text(
                  error!,
                  style: const TextStyle(
                    color: CactusColors.danger,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ],
            ],
          ),
          actions: [
            TextButton(
              onPressed: busy ? null : () => Navigator.pop(ctx, false),
              child: Text(
                S.tr(lang, 'cancel'),
                style: TextStyle(color: pal.inkSecondary, fontWeight: FontWeight.w700),
              ),
            ),
            TextButton(
              onPressed: busy
                  ? null
                  : () async {
                      setDialog(() {
                        busy = true;
                        error = null;
                      });
                      final err = await ref.read(authProvider.notifier).deleteAccount(
                            password: isGuest ? null : pwdCtrl.text,
                            lang: lang,
                          );
                      if (!ctx.mounted) return;
                      if (err == null) {
                        Navigator.pop(ctx, true);
                      } else {
                        setDialog(() {
                          busy = false;
                          error = err;
                        });
                      }
                    },
              child: Text(
                S.tr(lang, 'delete_account_confirm'),
                style: const TextStyle(
                  color: CactusColors.danger,
                  fontWeight: FontWeight.w800,
                ),
              ),
            ),
          ],
        ),
      ),
    );
    pwdCtrl.dispose();
    if (deleted == true && mounted) {
      Navigator.of(context).popUntil((r) => r.isFirst);
    }
  }

  void _showPrivacyPolicy(String lang) {
    final url = '${ref.read(apiClientProvider).baseUrl}/privacy/?lang=$lang';
    Clipboard.setData(ClipboardData(text: url));
    ScaffoldMessenger.maybeOf(context)?.showSnackBar(
      SnackBar(
        behavior: SnackBarBehavior.floating,
        content: Text('${S.tr(lang, 'privacy_link_copied')}\n$url'),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);
    final themeMode = ref.watch(themeModeProvider);
    final prefs = ref.watch(preferencesProvider);
    final auth = ref.watch(authProvider);
    final pal = CactusPalette.of(context);
    final org = auth.user?['organization'] as Map?;

    return Scaffold(
      appBar: AppBar(
        leading: IconButton(
          icon: const Icon(LucideIcons.arrowLeft, size: 20),
          onPressed: () => Navigator.pop(context),
        ),
        title: Text(S.tr(lang, 'settings')),
      ),
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 520),
            child: ListView(
              padding: const EdgeInsets.fromLTRB(18, 8, 18, 32),
              children: [
                // 1. Account & Profile Section
                _SectionHeader(label: S.tr(lang, 'sec_account')),
                const SizedBox(height: 8),
                if (auth.isLoggedIn) ...[
                  CactusCard(
                    padding: const EdgeInsets.all(14),
                    onTap: () => showAvatarPicker(context, ref),
                    child: Row(
                      children: [
                        UserAvatar(
                          seed: auth.user?['avatar_seed']?.toString(),
                          size: 52,
                        ),
                        const SizedBox(width: 14),
                        Expanded(
                          child: Text(
                            S.tr(lang, 'avatar_change'),
                            style: const TextStyle(
                              fontSize: 15,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                        ),
                        Icon(LucideIcons.chevronRight, size: 18, color: pal.inkMuted),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                  if (widget.onReplayTour != null) ...[
                    CactusCard(
                      padding: const EdgeInsets.all(14),
                      onTap: () {
                        Navigator.of(context).pop();
                        widget.onReplayTour!();
                      },
                      child: Row(
                        children: [
                          Container(
                            width: 52,
                            height: 52,
                            decoration: BoxDecoration(color: pal.surface2, shape: BoxShape.circle),
                            child: Icon(LucideIcons.compass, size: 22, color: pal.accentInk),
                          ),
                          const SizedBox(width: 14),
                          Expanded(
                            child: Text(
                              S.tr(lang, 'tour_replay'),
                              style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w700),
                            ),
                          ),
                          Icon(LucideIcons.chevronRight, size: 18, color: pal.inkMuted),
                        ],
                      ),
                    ),
                    const SizedBox(height: 12),
                  ],
                ],
                if (auth.isGuest)
                  CactusCard(
                    glowLime: true,
                    padding: const EdgeInsets.all(18),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Row(
                          children: [
                            Icon(LucideIcons.shieldAlert, size: 20, color: pal.accentInk),
                            const SizedBox(width: 10),
                            Expanded(
                              child: Text(
                                S.tr(lang, 'guest_upgrade_title'),
                                style: const TextStyle(
                                  fontSize: 16,
                                  fontWeight: FontWeight.w800,
                                ),
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 6),
                        Text(
                          S.tr(lang, 'guest_upgrade_sub'),
                          style: TextStyle(fontSize: 13, color: pal.inkSecondary),
                        ),
                        const SizedBox(height: 14),
                        CactusButton(
                          label: S.tr(lang, 'link_account_btn'),
                          icon: LucideIcons.userPlus,
                          compact: true,
                          onPressed: () {
                            Navigator.of(context).push(
                              MaterialPageRoute<void>(
                                builder: (_) => const AuthFormScreen(
                                  initialRegister: true,
                                  upgradeGuest: true,
                                ),
                              ),
                            );
                          },
                        ),
                      ],
                    ),
                  )
                else if (auth.isLoggedIn)
                  CactusCard(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        TextField(
                          controller: _nameCtrl,
                          decoration: InputDecoration(
                            labelText: S.tr(lang, 'display_name_label'),
                            prefixIcon: const Icon(LucideIcons.user, size: 18),
                          ),
                        ),
                        const SizedBox(height: 12),
                        TextField(
                          controller: _orgCtrl,
                          decoration: InputDecoration(
                            labelText: org != null
                                ? '${org['name']} (${org['invite_code'] ?? ''})'
                                : S.tr(lang, 'org_code_hint'),
                            hintText: S.tr(lang, 'org_code_hint'),
                            prefixIcon: Icon(
                              LucideIcons.building2,
                              size: 18,
                              color: pal.accentInk,
                            ),
                          ),
                        ),
                        const SizedBox(height: 12),
                        _SwitchTile(
                          icon: LucideIcons.eyeOff,
                          label: S.tr(lang, 'private_profile'),
                          value: _privateProfile,
                          onChanged: (v) => setState(() => _privateProfile = v),
                        ),
                        const SizedBox(height: 14),
                        CactusButton(
                          label: S.tr(lang, 'save'),
                          icon: LucideIcons.check,
                          compact: true,
                          loading: _saving,
                          onPressed: _saveProfile,
                        ),
                      ],
                    ),
                  ),

                const SizedBox(height: 22),

                // 2. Appearance (Dark / Light) & Language Section
                _SectionHeader(label: S.tr(lang, 'sec_appearance')),
                const SizedBox(height: 8),
                CactusCard(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(
                        S.tr(lang, 'language'),
                        style: TextStyle(
                          fontSize: 13,
                          fontWeight: FontWeight.w700,
                          color: pal.inkSecondary,
                        ),
                      ),
                      const SizedBox(height: 10),
                      Row(
                        children: [
                          ('uz', 'O\'zbek'),
                          ('ru', 'Русский'),
                          ('en', 'English'),
                        ].map((item) {
                          final sel = lang == item.$1;
                          return Expanded(
                            child: Padding(
                              padding: EdgeInsets.only(right: item.$1 == 'en' ? 0 : 8),
                              child: CactusPressable(
                                onTap: () =>
                                    ref.read(localeProvider.notifier).setLang(item.$1),
                                child: Container(
                                  padding: const EdgeInsets.symmetric(vertical: 11),
                                  decoration: BoxDecoration(
                                    color: sel ? CactusColors.lime : pal.surface2,
                                    borderRadius: BorderRadius.circular(13),
                                    border: Border.all(
                                      color: sel ? CactusColors.lime : pal.border,
                                    ),
                                  ),
                                  alignment: Alignment.center,
                                  child: Text(
                                    item.$2,
                                    style: TextStyle(
                                      fontSize: 13,
                                      fontWeight: FontWeight.w800,
                                      color: sel
                                          ? const Color(0xFF0E1109)
                                          : pal.inkPrimary,
                                    ),
                                  ),
                                ),
                              ),
                            ),
                          );
                        }).toList(),
                      ),
                      const Divider(height: 26),
                      Text(
                        S.tr(lang, 'theme'),
                        style: TextStyle(
                          fontSize: 13,
                          fontWeight: FontWeight.w700,
                          color: pal.inkSecondary,
                        ),
                      ),
                      const SizedBox(height: 10),
                      Row(
                        children: [
                          Expanded(
                            child: _ThemeOptionTile(
                              icon: LucideIcons.moon,
                              label: S.tr(lang, 'dark_mode'),
                              selected: themeMode == ThemeMode.dark,
                              onTap: () => ref
                                  .read(themeModeProvider.notifier)
                                  .setMode(ThemeMode.dark),
                            ),
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: _ThemeOptionTile(
                              icon: LucideIcons.sun,
                              label: S.tr(lang, 'light_mode'),
                              selected: themeMode == ThemeMode.light,
                              onTap: () => ref
                                  .read(themeModeProvider.notifier)
                                  .setMode(ThemeMode.light),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),

                const SizedBox(height: 22),

                // 3. Sound & Haptics Section
                _SectionHeader(label: S.tr(lang, 'sec_preferences')),
                const SizedBox(height: 8),
                CactusCard(
                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                  child: Column(
                    children: [
                      _SwitchTile(
                        icon: LucideIcons.volume2,
                        label: S.tr(lang, 'sound_fx'),
                        value: prefs.soundEnabled,
                        onChanged: (v) =>
                            ref.read(preferencesProvider.notifier).setSound(v),
                      ),
                      const Divider(height: 8),
                      _SwitchTile(
                        icon: LucideIcons.smartphone,
                        label: S.tr(lang, 'haptics'),
                        value: prefs.hapticsEnabled,
                        onChanged: (v) =>
                            ref.read(preferencesProvider.notifier).setHaptics(v),
                      ),
                    ],
                  ),
                ),

                const SizedBox(height: 22),

                // 4. App Version & Logout
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 4),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        S.tr(lang, 'app_version'),
                        style: TextStyle(fontSize: 12.5, color: pal.inkMuted),
                      ),
                      Text(
                        'v${AppEnv.appVersion}',
                        style: CactusTheme.mono(size: 12.5, color: pal.inkMuted),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 10),
                TextButton.icon(
                  onPressed: () => _showPrivacyPolicy(lang),
                  icon: Icon(LucideIcons.shieldCheck, size: 16, color: pal.inkSecondary),
                  label: Text(
                    S.tr(lang, 'privacy_policy'),
                    style: TextStyle(color: pal.inkSecondary, fontWeight: FontWeight.w700),
                  ),
                ),
                if (auth.isLoggedIn) ...[
                  const SizedBox(height: 16),
                  CactusButton(
                    label: S.tr(lang, 'logout'),
                    icon: LucideIcons.logOut,
                    isPrimary: false,
                    isDanger: true,
                    onPressed: () => _confirmLogout(lang),
                  ),
                  const SizedBox(height: 6),
                  TextButton(
                    onPressed: () => _confirmDeleteAccount(lang),
                    child: Text(
                      S.tr(lang, 'delete_account'),
                      style: const TextStyle(
                        color: CactusColors.danger,
                        fontWeight: FontWeight.w700,
                        decoration: TextDecoration.underline,
                        decorationColor: CactusColors.danger,
                      ),
                    ),
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _SectionHeader extends StatelessWidget {
  final String label;
  const _SectionHeader({required this.label});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Padding(
      padding: const EdgeInsets.only(left: 4),
      child: Text(
        label,
        style: CactusTheme.mono(
          size: 11,
          weight: FontWeight.w800,
          color: pal.inkMuted,
        ),
      ),
    );
  }
}

class _ThemeOptionTile extends StatelessWidget {
  final IconData icon;
  final String label;
  final bool selected;
  final VoidCallback onTap;

  const _ThemeOptionTile({
    required this.icon,
    required this.label,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CactusPressable(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 14),
        decoration: BoxDecoration(
          color: selected ? CactusColors.lime : pal.surface2,
          borderRadius: BorderRadius.circular(14),
          border: Border.all(
            color: selected ? CactusColors.lime : pal.border,
          ),
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              icon,
              size: 16,
              color: selected ? const Color(0xFF0E1109) : pal.inkPrimary,
            ),
            const SizedBox(width: 8),
            Flexible(
              child: Text(
                label,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(
                  fontSize: 13,
                  fontWeight: FontWeight.w800,
                  color: selected ? const Color(0xFF0E1109) : pal.inkPrimary,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _SwitchTile extends StatelessWidget {
  final IconData icon;
  final String label;
  final bool value;
  final ValueChanged<bool> onChanged;

  const _SwitchTile({
    required this.icon,
    required this.label,
    required this.value,
    required this.onChanged,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Row(
      children: [
        Icon(icon, size: 18, color: pal.accentInk),
        const SizedBox(width: 12),
        Expanded(
          child: Text(
            label,
            style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600),
          ),
        ),
        Switch.adaptive(
          value: value,
          activeTrackColor: CactusColors.lime,
          activeThumbColor: Colors.white,
          onChanged: onChanged,
        ),
      ],
    );
  }
}


/// Round icon button (back, bell, trophy) used in screen headers.
class CactusCircleButton extends StatelessWidget {
  final IconData icon;
  final VoidCallback? onTap;
  final double size;
  final Color? iconColor;
  final Widget? badge;

  const CactusCircleButton({
    super.key,
    required this.icon,
    this.onTap,
    this.size = 44,
    this.iconColor,
    this.badge,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CactusPressable(
      onTap: onTap,
      child: Stack(
        clipBehavior: Clip.none,
        children: [
          Container(
            width: size,
            height: size,
            decoration: BoxDecoration(color: pal.surface2, shape: BoxShape.circle),
            child: Icon(icon, size: size * 0.45, color: iconColor ?? pal.inkPrimary),
          ),
          if (badge != null) Positioned(top: -2, right: -2, child: badge!),
        ],
      ),
    );
  }
}

/// Section title with an optional trailing action ("Barchasi").
class CactusSectionHeader extends StatelessWidget {
  final String title;
  final String? action;
  final VoidCallback? onAction;

  const CactusSectionHeader({super.key, required this.title, this.action, this.onAction});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Row(
      children: [
        Expanded(
          child: Text(title, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
        ),
        if (action != null)
          GestureDetector(
            onTap: onAction,
            child: Text(action!, style: TextStyle(fontSize: 13, color: pal.inkSecondary)),
          ),
      ],
    );
  }
}

/// Pill filter chip: lime when selected, grey otherwise.
class CactusPillChip extends StatelessWidget {
  final String label;
  final bool selected;
  final VoidCallback onTap;

  const CactusPillChip({super.key, required this.label, required this.selected, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CactusPressable(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 160),
        padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 10),
        decoration: BoxDecoration(
          color: selected ? CactusColors.lime : pal.surface2,
          borderRadius: BorderRadius.circular(999),
        ),
        child: Text(
          label,
          style: TextStyle(
            fontSize: 14,
            fontWeight: FontWeight.w600,
            color: selected ? const Color(0xFF10171A) : pal.inkPrimary,
          ),
        ),
      ),
    );
  }
}
