import 'package:flutter/material.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';

/// reputation badge: gray (0-20), bronze (21-40), silver (41-70),
/// gold with a glow (71-90), platinum with an animated pulse (91-99) and a
/// cactus crown for Hall of Fame members (Reputation 100).
class ReputationBadge extends StatefulWidget {
  final int reputation;
  final bool hallOfFame;
  final double size;

  const ReputationBadge({
    super.key,
    required this.reputation,
    this.hallOfFame = false,
    this.size = 20,
  });

  static const gray = Color(0xFF9CA3AF);
  static const bronze = Color(0xFFCD7F32);
  static const silver = Color(0xFFC7CED6);
  static const gold = Color(0xFFFFC53D);
  static const platinum = Color(0xFFB9E6F2);

  static Color colorFor(int rep, {bool hof = false}) {
    if (hof || rep >= 100) return gold;
    if (rep >= 91) return platinum;
    if (rep >= 71) return gold;
    if (rep >= 41) return silver;
    if (rep >= 21) return bronze;
    return gray;
  }

  @override
  State<ReputationBadge> createState() => _ReputationBadgeState();
}

class _ReputationBadgeState extends State<ReputationBadge>
    with SingleTickerProviderStateMixin {
  AnimationController? _pulse;

  bool get _crown => widget.hallOfFame || widget.reputation >= 100;
  bool get _platinum => !_crown && widget.reputation >= 91;
  bool get _gold =>
      !_crown && widget.reputation >= 71 && widget.reputation < 91;

  @override
  void initState() {
    super.initState();
    _sync();
  }

  @override
  void didUpdateWidget(covariant ReputationBadge old) {
    super.didUpdateWidget(old);
    _sync();
  }

  void _sync() {
    if (_platinum && _pulse == null) {
      _pulse = AnimationController(
        vsync: this,
        duration: const Duration(milliseconds: 1600),
      )..repeat(reverse: true);
    } else if (!_platinum && _pulse != null) {
      _pulse!.dispose();
      _pulse = null;
    }
  }

  @override
  void dispose() {
    _pulse?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final s = widget.size;
    final color = ReputationBadge.colorFor(
      widget.reputation,
      hof: widget.hallOfFame,
    );
    final empty = widget.reputation < 21 && !_crown;

    Widget circle(double glow) => Container(
      width: s,
      height: s,
      alignment: Alignment.center,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        // The Newcomer badge is an empty gray ring.
        color: empty ? Colors.transparent : color,
        border: Border.all(
          color: empty ? color : Colors.white.withValues(alpha: 0.85),
          width: s >= 30 ? 2.5 : 1.5,
        ),
        boxShadow: glow > 0
            ? [
                BoxShadow(
                  color: color.withValues(alpha: 0.75),
                  blurRadius: s * 0.45 * glow,
                  spreadRadius: s * 0.06 * glow,
                ),
              ]
            : null,
      ),
      child: _crown
          ? Icon(
              LucideIcons.crown,
              size: s * 0.56,
              color: const Color(0xFF10171A),
            )
          : null,
    );

    final label = _crown ? 'Hall of Fame' : 'Reputation ${widget.reputation}';
    if (_pulse != null) {
      return Semantics(
        label: label,
        child: AnimatedBuilder(
          animation: _pulse!,
          builder: (_, _) => circle(0.4 + 0.8 * _pulse!.value),
        ),
      );
    }
    return Semantics(label: label, child: circle(_gold || _crown ? 0.8 : 0));
  }
}
