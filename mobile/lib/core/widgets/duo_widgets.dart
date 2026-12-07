import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../state/app_providers.dart';
import '../theme/cactus_theme.dart';

/// Tactile 3D Button with real bottom-lip compression physics.
/// Built without Positioned(left:0, right:0) so it works safely inside both Column and Row!
class DuoButton extends ConsumerStatefulWidget {
  final String label;
  final IconData? icon;
  final VoidCallback? onPressed;
  final bool isPrimary;
  final bool isDanger;
  final bool isGold;
  final bool loading;
  final bool compact;

  const DuoButton({
    super.key,
    required this.label,
    this.icon,
    this.onPressed,
    this.isPrimary = true,
    this.isDanger = false,
    this.isGold = false,
    this.loading = false,
    this.compact = false,
  });

  @override
  ConsumerState<DuoButton> createState() => _DuoButtonState();
}

class _DuoButtonState extends ConsumerState<DuoButton> {
  bool _down = false;

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final disabled = widget.onPressed == null || widget.loading;

    final Color faceColor;
    final Color fgColor;
    final Color? borderColor;

    if (disabled) {
      faceColor = pal.surface2;
      fgColor = pal.inkMuted;
      borderColor = null;
    } else if (widget.isDanger) {
      faceColor = CactusColors.danger;
      fgColor = Colors.white;
      borderColor = null;
    } else if (widget.isGold) {
      faceColor = const Color(0xFFFFC800);
      fgColor = const Color(0xFF141208);
      borderColor = null;
    } else if (widget.isPrimary) {
      faceColor = CactusColors.lime;
      fgColor = const Color(0xFF0E1208);
      borderColor = null;
    } else {
      faceColor = pal.surface2;
      fgColor = pal.inkPrimary;
      borderColor = null;
    }

    final double faceHeight = widget.compact ? 44 : 54;
    final raw = widget.label;
    // Sentence case reads calmer than shouting ALL CAPS labels.
    final label = raw == raw.toUpperCase() && raw.length > 1
        ? raw[0] + raw.substring(1).toLowerCase()
        : raw;

    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTapDown: disabled ? null : (_) => setState(() => _down = true),
      onTapUp: disabled ? null : (_) => setState(() => _down = false),
      onTapCancel: disabled ? null : () => setState(() => _down = false),
      onTap: disabled
          ? null
          : () {
              if (ref.read(preferencesProvider).hapticsEnabled) {
                HapticFeedback.selectionClick();
              }
              widget.onPressed!();
            },
      child: AnimatedScale(
        duration: const Duration(milliseconds: 90),
        scale: _down && !disabled ? 0.97 : 1.0,
        child: Container(
          height: faceHeight,
          padding: EdgeInsets.symmetric(horizontal: widget.compact ? 18 : 22),
          decoration: BoxDecoration(
            color: faceColor,
            borderRadius: BorderRadius.circular(999),
            border: borderColor != null
                ? Border.all(color: borderColor, width: 1.2)
                : null,
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.center,
            mainAxisSize: widget.compact ? MainAxisSize.min : MainAxisSize.max,
            children: [
              if (widget.loading)
                SizedBox(
                  width: 18,
                  height: 18,
                  child: CircularProgressIndicator(strokeWidth: 2.4, color: fgColor),
                )
              else if (widget.icon != null) ...[
                Icon(widget.icon, size: widget.compact ? 16 : 19, color: fgColor),
                const SizedBox(width: 8),
              ],
              if (!widget.loading)
                Flexible(
                  child: Text(
                    label,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      color: fgColor,
                      fontSize: widget.compact ? 14 : 16,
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

/// glossy rounded Progress Bar with distinct track contrast & specular highlight.
class DuoProgressBar extends StatelessWidget {
  final double value;
  final Color? fillColor;
  final double height;

  const DuoProgressBar({
    super.key,
    required this.value,
    this.fillColor,
    this.height = 16,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final fill = fillColor ?? CactusColors.lime;
    final clamped = value.clamp(0.06, 1.0);
    final trackColor = pal.isDark
        ? const Color(0xFF2B3541)
        : const Color(0xFFE0E6DD);

    return Container(
      height: height,
      decoration: BoxDecoration(
        color: trackColor,
        borderRadius: BorderRadius.circular(99),
      ),
      clipBehavior: Clip.antiAlias,
      child: FractionallySizedBox(
        alignment: Alignment.centerLeft,
        widthFactor: clamped,
        child: Stack(
          children: [
            Container(
              decoration: BoxDecoration(
                color: fill,
                borderRadius: BorderRadius.circular(99),
              ),
            ),
            Positioned(
              top: height * 0.20,
              left: 8,
              right: 8,
              height: height * 0.24,
              child: Container(
                decoration: BoxDecoration(
                  color: Colors.white.withValues(alpha: 0.34),
                  borderRadius: BorderRadius.circular(99),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Survey / Lesson 3D Selectable Option Card.
class DuoOptionTile extends StatefulWidget {
  final String title;
  final String? subtitle;
  final Widget? leading;
  final IconData? icon;
  final Color? iconColor;
  final bool selected;
  final VoidCallback onTap;

  const DuoOptionTile({
    super.key,
    required this.title,
    this.subtitle,
    this.leading,
    this.icon,
    this.iconColor,
    required this.selected,
    required this.onTap,
  });

  @override
  State<DuoOptionTile> createState() => _DuoOptionTileState();
}

class _DuoOptionTileState extends State<DuoOptionTile> {
  bool _down = false;

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final borderCol = widget.selected ? pal.accentInk : pal.border;
    final bgCol = widget.selected ? pal.accentTint : pal.surface1;
    const double lip = 3.5;
    final double pressDy = _down ? 2.5 : 0.0;

    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTapDown: (_) => setState(() => _down = true),
      onTapUp: (_) => setState(() => _down = false),
      onTapCancel: () => setState(() => _down = false),
      onTap: () {
        HapticFeedback.selectionClick();
        widget.onTap();
      },
      child: AnimatedPadding(
        duration: const Duration(milliseconds: 55),
        padding: EdgeInsets.only(top: pressDy),
        child: Container(
          decoration: BoxDecoration(
            color: borderCol,
            borderRadius: BorderRadius.circular(18),
          ),
          padding: EdgeInsets.only(bottom: lip - pressDy),
          child: Container(
            constraints: const BoxConstraints(minHeight: 62),
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 13),
            decoration: BoxDecoration(
              color: bgCol,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: borderCol, width: 1.8),
            ),
            child: Row(
              children: [
                if (widget.leading != null) ...[
                  widget.leading!,
                  const SizedBox(width: 14),
                ] else if (widget.icon != null) ...[
                  Container(
                    width: 40,
                    height: 40,
                    decoration: BoxDecoration(
                      color: (widget.iconColor ?? pal.accentInk)
                          .withValues(alpha: 0.16),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Icon(
                      widget.icon,
                      size: 21,
                      color: widget.iconColor ?? pal.accentInk,
                    ),
                  ),
                  const SizedBox(width: 14),
                ],
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Text(
                        widget.title,
                        style: TextStyle(
                          fontSize: 15.5,
                          fontWeight: FontWeight.w800,
                          color:
                              widget.selected ? pal.accentInk : pal.inkPrimary,
                        ),
                      ),
                      if (widget.subtitle != null &&
                          widget.subtitle!.isNotEmpty) ...[
                        const SizedBox(height: 2),
                        Text(
                          widget.subtitle!,
                          style: TextStyle(
                            fontSize: 13,
                            color: pal.inkSecondary,
                          ),
                        ),
                      ],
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

/// Unified-outline Speech Bubble (zero seam line across the tail pointer!).
class DuoSpeechBubble extends StatelessWidget {
  final String text;
  final bool pointerLeft;

  const DuoSpeechBubble({
    super.key,
    required this.text,
    this.pointerLeft = true,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CustomPaint(
      painter: _UnifiedSpeechBubblePainter(
        fill: pal.surface1,
        stroke: pal.border,
        pointerLeft: pointerLeft,
      ),
      child: Padding(
        padding: EdgeInsets.fromLTRB(
          pointerLeft ? 24 : 16,
          12,
          16,
          pointerLeft ? 12 : 20,
        ),
        child: Text(
          text,
          textAlign: pointerLeft ? TextAlign.left : TextAlign.center,
          style: TextStyle(
            fontSize: 15,
            fontWeight: FontWeight.w700,
            color: pal.inkPrimary,
            height: 1.34,
          ),
        ),
      ),
    );
  }
}

class _UnifiedSpeechBubblePainter extends CustomPainter {
  final Color fill;
  final Color stroke;
  final bool pointerLeft;

  _UnifiedSpeechBubblePainter({
    required this.fill,
    required this.stroke,
    required this.pointerLeft,
  });

  @override
  void paint(Canvas canvas, Size size) {
    const r = 16.0;
    final Path bubblePath;

    if (pointerLeft) {
      const tailW = 9.0;
      final rect = Rect.fromLTWH(tailW, 0, size.width - tailW, size.height);
      final rrect = Path()
        ..addRRect(RRect.fromRectAndRadius(rect, const Radius.circular(r)));
      final midY = size.height * 0.5;
      final tail = Path()
        ..moveTo(tailW + 2, midY - 8)
        ..lineTo(0, midY)
        ..lineTo(tailW + 2, midY + 8)
        ..close();
      bubblePath = Path.combine(PathOperation.union, rrect, tail);
    } else {
      const tailH = 8.0;
      final rect = Rect.fromLTWH(0, 0, size.width, size.height - tailH);
      final rrect = Path()
        ..addRRect(RRect.fromRectAndRadius(rect, const Radius.circular(r)));
      final midX = size.width * 0.5;
      final tail = Path()
        ..moveTo(midX - 8, size.height - tailH - 2)
        ..lineTo(midX, size.height)
        ..lineTo(midX + 8, size.height - tailH - 2)
        ..close();
      bubblePath = Path.combine(PathOperation.union, rrect, tail);
    }

    canvas.drawPath(bubblePath, Paint()..color = fill);
    canvas.drawPath(
      bubblePath,
      Paint()
        ..color = stroke
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.0
        ..strokeJoin = StrokeJoin.round,
    );
  }

  @override
  bool shouldRepaint(covariant _UnifiedSpeechBubblePainter old) =>
      old.fill != fill ||
      old.stroke != stroke ||
      old.pointerLeft != pointerLeft;
}

/// `Lesson Complete!` Colored-Header Stat Box (`XP` / `ANIQLIK` / `REYTING`).
class DuoStatBox extends StatelessWidget {
  final String header;
  final String value;
  final IconData icon;
  final Color color;

  const DuoStatBox({
    super.key,
    required this.header,
    required this.value,
    required this.icon,
    required this.color,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final headerFg =
        color == CactusColors.lime || color == const Color(0xFFFFC800)
            ? const Color(0xFF0E1208)
            : Colors.white;
    final valCol = (!pal.isDark && color == CactusColors.lime)
        ? CactusColors.limeDeepInk
        : color;

    return Container(
      decoration: BoxDecoration(
        color: color,
        borderRadius: BorderRadius.circular(18),
      ),
      padding: const EdgeInsets.fromLTRB(2.5, 6, 2.5, 2.5),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(
            header.toUpperCase(),
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w900,
              letterSpacing: 0.6,
              color: headerFg,
            ),
          ),
          const SizedBox(height: 5),
          Container(
            width: double.infinity,
            padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 8),
            decoration: BoxDecoration(
              color: pal.surface1,
              borderRadius: BorderRadius.circular(15),
            ),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(icon, size: 19, color: valCol),
                const SizedBox(width: 6),
                Flexible(
                  child: Text(
                    value,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.w900,
                      color: valCol,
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

/// 3-star rating row. Earned stars are solid gold, missing ones are dim slate.
/// The middle star sits slightly higher (arc), like crowns/stars.
class DuoStars extends StatelessWidget {
  final int earned; // 0..3
  final double size;
  final bool animate;

  const DuoStars({
    super.key,
    required this.earned,
    this.size = 16,
    this.animate = false,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final off = pal.isDark ? const Color(0xFF3A4552) : const Color(0xFFD3DAD0);
    return Row(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.end,
      children: List.generate(3, (i) {
        final on = i < earned;
        final lift = i == 1 ? size * 0.22 : 0.0;
        Widget star = Icon(
          Icons.star_rounded,
          size: size,
          color: on ? const Color(0xFFFFC800) : off,
        );
        if (animate && on) {
          star = TweenAnimationBuilder<double>(
            tween: Tween(begin: 0.0, end: 1.0),
            duration: Duration(milliseconds: 420 + i * 260),
            curve: Curves.elasticOut,
            builder: (_, v, child) => Transform.scale(scale: v, child: child),
            child: star,
          );
        }
        return Padding(
          padding: EdgeInsets.only(bottom: lift, left: i == 0 ? 0 : size * 0.04),
          child: star,
        );
      }),
    );
  }
}