import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../theme/cactus_theme.dart';

enum CactusMood {
  wave,
  happy,
  jump,
  detective,
  cool,
  thinking,
  idea,
  warning,
  sad,
  sleeping,
  love,
  trophy,
  shield,
  crown,
}

/// 100% Custom Procedural Vector + 60FPS Animated "Cactus" Chibi Robot Mascot,
/// sculpted to match the reference artwork (`Милый робот-кактус с неоновыми акцентами.png`).
class CactusMascot extends StatefulWidget {
  final CactusMood mood;
  final double size;
  final VoidCallback? onTap;
  final bool interactiveBounce;

  const CactusMascot({
    super.key,
    this.mood = CactusMood.wave,
    this.size = 150,
    this.onTap,
    this.interactiveBounce = true,
  });

  @override
  State<CactusMascot> createState() => _CactusMascotState();
}

class _CactusMascotState extends State<CactusMascot>
    with TickerProviderStateMixin {
  late final AnimationController _loopCtrl;
  late final AnimationController _tapCtrl;

  @override
  void initState() {
    super.initState();
    _loopCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 3400),
    )..repeat();

    _tapCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 460),
    );
  }

  @override
  void dispose() {
    _loopCtrl.dispose();
    _tapCtrl.dispose();
    super.dispose();
  }

  void _handleTap() {
    if (widget.interactiveBounce) {
      HapticFeedback.selectionClick();
      _tapCtrl.forward(from: 0);
    }
    widget.onTap?.call();
  }

  @override
  Widget build(BuildContext context) {
    final core = RepaintBoundary(
      child: SizedBox(
        width: widget.size,
        height: widget.size,
        child: AnimatedBuilder(
          animation: Listenable.merge([_loopCtrl, _tapCtrl]),
          builder: (context, _) {
            final t = _loopCtrl.value * 2 * math.pi;
            final tapT = _tapCtrl.value;
            final jumpBoost = tapT > 0
                ? math.sin(tapT * math.pi) * (widget.size * 0.085)
                : 0.0;
            final squashX = tapT > 0
                ? 1.0 + 0.065 * math.sin(tapT * math.pi * 2)
                : 1.0;
            final squashY = tapT > 0
                ? 1.0 - 0.065 * math.sin(tapT * math.pi * 2)
                : 1.0;

            return CustomPaint(
              painter: _CactusRobotPainter(
                mood: widget.mood,
                phase: t,
                loopFraction: _loopCtrl.value,
                jumpBoost: jumpBoost,
                scaleX: squashX,
                scaleY: squashY,
              ),
            );
          },
        ),
      ),
    );

    if (!widget.interactiveBounce && widget.onTap == null) return core;
    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTap: _handleTap,
      child: core,
    );
  }
}

class _CactusRobotPainter extends CustomPainter {
  final CactusMood mood;
  final double phase;
  final double loopFraction;
  final double jumpBoost;
  final double scaleX;
  final double scaleY;

  _CactusRobotPainter({
    required this.mood,
    required this.phase,
    required this.loopFraction,
    required this.jumpBoost,
    required this.scaleX,
    required this.scaleY,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final s = math.min(size.width, size.height);
    final cx = size.width / 2;
    final cy = size.height / 2;

    final double bobAmp = switch (mood) {
      CactusMood.jump || CactusMood.trophy => s * 0.038,
      CactusMood.sleeping => s * 0.012,
      _ => s * 0.022,
    };
    final double bobFreq =
        (mood == CactusMood.jump || mood == CactusMood.warning) ? 2.0 : 1.0;
    final hoverY = -math.sin(phase * bobFreq) * bobAmp - jumpBoost;

    // 1. Soft Oval Hover Shadow
    final shadowScale = (1.0 + hoverY / (s * 0.5)).clamp(0.70, 1.10);
    canvas.drawOval(
      Rect.fromCenter(
        center: Offset(cx, s * 0.90),
        width: s * 0.42 * shadowScale,
        height: s * 0.062 * shadowScale,
      ),
      Paint()..color = Colors.black.withValues(alpha: 0.24 * shadowScale),
    );

    // Thruster hover ring when jumping
    if (mood == CactusMood.jump || jumpBoost > 1.0) {
      final ringPulse = (loopFraction * 2) % 1.0;
      canvas.drawOval(
        Rect.fromCenter(
          center: Offset(cx, s * 0.85),
          width: s * (0.20 + ringPulse * 0.20),
          height: s * (0.036 + ringPulse * 0.024),
        ),
        Paint()
          ..color =
              CactusColors.lime.withValues(alpha: (1.0 - ringPulse) * 0.60)
          ..style = PaintingStyle.stroke
          ..strokeWidth = s * 0.013,
      );
    }

    canvas.save();
    canvas.translate(cx, cy + hoverY);
    canvas.scale(scaleX, scaleY);

    if (mood == CactusMood.crown) {
      _drawRoyalCape(canvas, s);
    }

    // 2. Green Hover Nozzle Under Egg Belly
    final nozzleRect = Rect.fromCenter(
      center: Offset(0, s * 0.305),
      width: s * 0.16,
      height: s * 0.085,
    );
    canvas.drawOval(
      nozzleRect,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [Color(0xFF4BB80E), Color(0xFF8EF21E)],
        ).createShader(nozzleRect),
    );

    // 3. Plump Cactus Paddle Left Arm
    _drawPaddleArm(canvas, s, isLeft: true);

    // 4. Chubby Egg-Shaped Sci-Fi Body
    _drawEggTorso(canvas, s);

    // 5. Plump Cactus Paddle Right Arm
    _drawPaddleArm(canvas, s, isLeft: false);

    // 6. Chibi Head + Sculpted 3-Leaf Cactus Crown + Visor + Ear Pod
    final double headTilt = switch (mood) {
      CactusMood.thinking => -0.06 + 0.02 * math.sin(phase),
      CactusMood.sad => 0.05,
      CactusMood.wave => -0.04 + 0.03 * math.sin(phase),
      _ => -0.02 + 0.02 * math.sin(phase),
    };
    canvas.save();
    canvas.translate(0, -s * 0.055);
    canvas.rotate(headTilt);
    _drawChibiHead(canvas, s);
    canvas.restore();

    // 7. Clean Integrated Props
    _drawCleanProps(canvas, s);

    canvas.restore();
  }

  void _drawRoyalCape(Canvas canvas, double s) {
    final cape = Path()
      ..moveTo(-s * 0.17, s * 0.08)
      ..quadraticBezierTo(-s * 0.33, s * 0.23, -s * 0.28, s * 0.33)
      ..lineTo(s * 0.28, s * 0.33)
      ..quadraticBezierTo(s * 0.33, s * 0.23, s * 0.17, s * 0.08)
      ..close();
    canvas.drawPath(
      cape,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [Color(0xFF58CC02), Color(0xFF2B7A0B)],
        ).createShader(Rect.fromLTWH(-s * 0.33, s * 0.08, s * 0.66, s * 0.26)),
    );
  }

  void _drawPaddleArm(Canvas canvas, double s, {required bool isLeft}) {
    final Offset pivot =
        isLeft ? Offset(-s * 0.20, s * 0.12) : Offset(s * 0.20, s * 0.12);

    // Dark shoulder cuff socket
    canvas.drawOval(
      Rect.fromCenter(center: pivot, width: s * 0.085, height: s * 0.12),
      Paint()..color = const Color(0xFF2B3531),
    );

    double angle;
    if (isLeft) {
      angle = switch (mood) {
        CactusMood.wave => 2.25 + 0.28 * math.sin(phase * 2.0),
        CactusMood.jump || CactusMood.trophy => 2.38 + 0.12 * math.sin(phase * 2),
        CactusMood.love => -0.45,
        _ => 0.55 + 0.07 * math.sin(phase),
      };
    } else {
      angle = switch (mood) {
        CactusMood.jump => -2.38 - 0.12 * math.sin(phase * 2),
        CactusMood.idea => -2.20,
        CactusMood.detective => -1.10 + 0.05 * math.sin(phase),
        CactusMood.trophy => -2.05,
        CactusMood.love => 0.45,
        _ => -0.62 - 0.07 * math.sin(phase),
      };
    }

    canvas.save();
    canvas.translate(pivot.dx, pivot.dy);
    canvas.rotate(angle);

    // Plump organic teardrop cactus paddle (wider rounded tip like reference!)
    final paddleRect = Rect.fromLTWH(-s * 0.068, -s * 0.01, s * 0.136, s * 0.205);
    final paddleRRect = RRect.fromRectAndCorners(
      paddleRect,
      topLeft: Radius.circular(s * 0.05),
      topRight: Radius.circular(s * 0.05),
      bottomLeft: Radius.circular(s * 0.075),
      bottomRight: Radius.circular(s * 0.075),
    );
    canvas.drawRRect(
      paddleRRect,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: const [Color(0xFF72DD18), Color(0xFF47AA09)],
        ).createShader(paddleRect),
    );
    canvas.restore();
  }

  void _drawEggTorso(Canvas canvas, double s) {
    final torsoRect = Rect.fromCenter(
      center: Offset(0, s * 0.165),
      width: s * 0.44,
      height: s * 0.28,
    );
    final torsoRRect = RRect.fromRectAndCorners(
      torsoRect,
      topLeft: Radius.circular(s * 0.14),
      topRight: Radius.circular(s * 0.14),
      bottomLeft: Radius.circular(s * 0.22),
      bottomRight: Radius.circular(s * 0.22),
    );

    canvas.save();
    canvas.clipRRect(torsoRRect);

    // Warm creamy pearl shell matching reference
    canvas.drawRect(
      torsoRect,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            Color(0xFFF4F3EE),
            Color(0xFFE6E4DC),
            Color(0xFFCECCC2),
          ],
        ).createShader(torsoRect),
    );

    // Dark slate neck collar band
    canvas.drawRect(
      Rect.fromLTWH(-s * 0.24, s * 0.025, s * 0.48, s * 0.068),
      Paint()..color = const Color(0xFF2D3633),
    );

    // Lime side armor curves
    final limeTrim = Paint()
      ..color = const Color(0xFF6CD914)
      ..style = PaintingStyle.stroke
      ..strokeWidth = s * 0.022
      ..strokeCap = StrokeCap.round;
    canvas.drawArc(
      Rect.fromCircle(center: Offset(-s * 0.22, s * 0.135), radius: s * 0.105),
      -math.pi * 0.38,
      math.pi * 0.82,
      false,
      limeTrim,
    );
    canvas.drawArc(
      Rect.fromCircle(center: Offset(s * 0.22, s * 0.135), radius: s * 0.105),
      math.pi * 0.56,
      math.pi * 0.82,
      false,
      limeTrim,
    );

    // Subtle dark hip pods
    final hipPaint = Paint()..color = const Color(0xFF2D3633);
    canvas.drawOval(
      Rect.fromCenter(
        center: Offset(-s * 0.13, s * 0.265),
        width: s * 0.085,
        height: s * 0.095,
      ),
      hipPaint,
    );
    canvas.drawOval(
      Rect.fromCenter(
        center: Offset(s * 0.13, s * 0.265),
        width: s * 0.085,
        height: s * 0.095,
      ),
      hipPaint,
    );

    canvas.restore();

    // Rounded-Square Green Cactus Chest Emblem
    final chestOuter = RRect.fromRectAndRadius(
      Rect.fromCenter(
        center: Offset(0, s * 0.148),
        width: s * 0.108,
        height: s * 0.108,
      ),
      Radius.circular(s * 0.034),
    );
    canvas.drawRRect(chestOuter, Paint()..color = const Color(0xFFF5F4F0));
    final chestInner = chestOuter.deflate(s * 0.011);
    canvas.drawRRect(chestInner, Paint()..color = const Color(0xFF235218));
    _drawMiniCactusGlyph(canvas, Offset(0, s * 0.148), s * 0.052);
  }

  void _drawChibiHead(Canvas canvas, double s) {
    // A. Lush 3-Paddle Cactus Crown (overlapping plump leaves like reference!)
    final sway = 0.045 * math.sin(phase - 0.5);
    canvas.save();
    canvas.translate(-s * 0.015, -s * 0.185);
    canvas.rotate(sway);

    // Center-back tall bright lime paddle
    final midLeaf = Rect.fromCenter(
      center: Offset(s * 0.005, -s * 0.095),
      width: s * 0.145,
      height: s * 0.22,
    );
    canvas.drawOval(
      midLeaf,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [Color(0xFF8BE223), Color(0xFF56BA0E)],
        ).createShader(midLeaf),
    );

    // Left plump angled cactus leaf (overlapping center)
    canvas.save();
    canvas.translate(-s * 0.068, -s * 0.055);
    canvas.rotate(-0.48);
    canvas.drawOval(
      Rect.fromCenter(
        center: Offset.zero,
        width: s * 0.145,
        height: s * 0.215,
      ),
      Paint()..color = const Color(0xFF57C411),
    );
    canvas.restore();

    // Right plump angled cactus leaf
    canvas.save();
    canvas.translate(s * 0.075, -s * 0.048);
    canvas.rotate(0.46);
    canvas.drawOval(
      Rect.fromCenter(
        center: Offset.zero,
        width: s * 0.132,
        height: s * 0.195,
      ),
      Paint()..color = const Color(0xFF4DB30C),
    );
    canvas.restore();

    // Deeper green base shadow nestled into helmet dip
    canvas.drawOval(
      Rect.fromCenter(
        center: Offset(0, -s * 0.005),
        width: s * 0.22,
        height: s * 0.08,
      ),
      Paint()..color = const Color(0xFF3E9808),
    );
    canvas.restore();

    // B. Right Angled Antenna + Glossy Neon-Lime Sphere
    canvas.save();
    canvas.translate(s * 0.23, -s * 0.135);
    canvas.rotate(0.24 + 0.04 * math.sin(phase - 0.3));
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(-s * 0.020, -s * 0.125, s * 0.040, s * 0.125),
        Radius.circular(s * 0.016),
      ),
      Paint()..color = const Color(0xFF2B3531),
    );
    final orbC = Offset(0, -s * 0.152);
    canvas.drawCircle(
      orbC,
      s * 0.052,
      Paint()..color = const Color(0xFF8DF41B),
    );
    canvas.drawCircle(
      orbC + Offset(-s * 0.014, -s * 0.014),
      s * 0.018,
      Paint()..color = const Color(0xFFD9FF9C),
    );
    canvas.restore();

    // C. Left Lime Ear Accent
    canvas.drawOval(
      Rect.fromCenter(
        center: Offset(-s * 0.285, -s * 0.01),
        width: s * 0.068,
        height: s * 0.145,
      ),
      Paint()..color = const Color(0xFF72DF14),
    );

    // D. Chubby Rounded Creamy-White Robot Helmet
    final headRect = Rect.fromCenter(
      center: Offset(-s * 0.01, -s * 0.01),
      width: s * 0.56,
      height: s * 0.41,
    );
    final headRRect = RRect.fromRectAndRadius(
      headRect,
      Radius.circular(s * 0.195),
    );
    canvas.save();
    canvas.clipRRect(headRRect);
    canvas.drawRect(
      headRect,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            Color(0xFFF6F5F0),
            Color(0xFFEAE8E0),
            Color(0xFFD2CFC4),
          ],
        ).createShader(headRect),
    );
    // Right-side soft 3D helmet contour band
    canvas.drawArc(
      Rect.fromCircle(center: Offset(s * 0.02, 0), radius: s * 0.22),
      -math.pi * 0.35,
      math.pi * 0.70,
      false,
      Paint()
        ..color = const Color(0xFFC5C2B6)
        ..style = PaintingStyle.stroke
        ..strokeWidth = s * 0.016,
    );
    canvas.restore();

    // E. 3D Right Headphone Pod with Cactus Emblem
    final earC = Offset(s * 0.262, -s * 0.01);
    canvas.drawOval(
      Rect.fromCenter(
        center: earC + Offset(-s * 0.018, 0),
        width: s * 0.115,
        height: s * 0.215,
      ),
      Paint()..color = const Color(0xFF2B3531),
    );
    canvas.drawOval(
      Rect.fromCenter(
        center: earC,
        width: s * 0.115,
        height: s * 0.205,
      ),
      Paint()..color = const Color(0xFFEFECE4),
    );
    canvas.drawOval(
      Rect.fromCenter(
        center: earC + Offset(s * 0.012, 0),
        width: s * 0.076,
        height: s * 0.14,
      ),
      Paint()..color = const Color(0xFF235218),
    );
    _drawMiniCactusGlyph(canvas, earC + Offset(s * 0.012, 0), s * 0.048);

    // F. Bright Lime Visor Bezel + Deep Forest Screen
    final visorCenter = Offset(-s * 0.032, -s * 0.005);
    final visorOuter = RRect.fromRectAndRadius(
      Rect.fromCenter(
        center: visorCenter,
        width: s * 0.425,
        height: s * 0.265,
      ),
      Radius.circular(s * 0.105),
    );
    canvas.drawRRect(visorOuter, Paint()..color = const Color(0xFF7BE615));

    final visorInner = visorOuter.deflate(s * 0.018);
    canvas.drawRRect(visorInner, Paint()..color = const Color(0xFF142718));

    // G. Cute Glowing Neon LED Eyes
    _drawVisorEyes(canvas, s, visorCenter);

    if (mood == CactusMood.crown) {
      _drawGoldenCrown(canvas, s);
    } else if (mood == CactusMood.cool) {
      _drawShades(canvas, s, visorCenter);
    }
  }

  void _drawVisorEyes(Canvas canvas, double s, Offset vc) {
    final isBlinking =
        mood != CactusMood.sleeping && (loopFraction > 0.93 && loopFraction < 0.97);

    final glow = Paint()
      ..color = const Color(0xFF9BFF2B).withValues(alpha: 0.40)
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = s * 0.042
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 4);

    final stroke = Paint()
      ..color = const Color(0xFF9EFF2E)
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = s * 0.028;

    final lx = vc.dx - s * 0.084;
    final rx = vc.dx + s * 0.084;
    final ey = vc.dy;

    if (isBlinking || mood == CactusMood.sleeping) {
      for (final x in [lx, rx]) {
        final rect = Rect.fromCenter(
          center: Offset(x, ey),
          width: s * 0.082,
          height: s * 0.042,
        );
        canvas.drawArc(rect, 0.15 * math.pi, 0.70 * math.pi, false, stroke);
      }
      return;
    }

    if (mood == CactusMood.sad) {
      for (final (x, dir) in [(lx, -1.0), (rx, 1.0)]) {
        canvas.drawLine(
          Offset(x - s * 0.036, ey + dir * s * 0.012),
          Offset(x + s * 0.036, ey - dir * s * 0.012),
          stroke,
        );
      }
      canvas.drawCircle(
        Offset(rx + s * 0.034, ey + s * 0.042),
        s * 0.016,
        Paint()..color = const Color(0xFF1CB0F6),
      );
      return;
    }

    if (mood == CactusMood.warning || mood == CactusMood.thinking) {
      for (final x in [lx, rx]) {
        final r = Rect.fromCenter(
          center: Offset(x, ey),
          width: s * 0.058,
          height: s * 0.076,
        );
        canvas.drawOval(r, glow);
        canvas.drawOval(r, stroke);
      }
      return;
    }

    if (mood == CactusMood.detective) {
      final lOval = Rect.fromCenter(
        center: Offset(lx, ey),
        width: s * 0.058,
        height: s * 0.074,
      );
      canvas.drawOval(lOval, glow);
      canvas.drawOval(lOval, stroke);
      final winkRect = Rect.fromCenter(
        center: Offset(rx, ey + s * 0.016),
        width: s * 0.088,
        height: s * 0.076,
      );
      canvas.drawArc(winkRect, math.pi * 1.15, math.pi * 0.70, false, stroke);
      return;
    }

    // Default signature adorable happy `^  ^` upward arcs from reference PNG!
    for (final x in [lx, rx]) {
      final rect = Rect.fromCenter(
        center: Offset(x, ey + s * 0.022),
        width: s * 0.098,
        height: s * 0.094,
      );
      canvas.drawArc(rect, math.pi * 1.12, math.pi * 0.76, false, glow);
      canvas.drawArc(rect, math.pi * 1.12, math.pi * 0.76, false, stroke);
    }
  }

  void _drawGoldenCrown(Canvas canvas, double s) {
    final c = Offset(-s * 0.01, -s * 0.29);
    final crown = Path()
      ..moveTo(c.dx - s * 0.11, c.dy + s * 0.055)
      ..lineTo(c.dx - s * 0.13, c.dy - s * 0.045)
      ..lineTo(c.dx - s * 0.055, c.dy)
      ..lineTo(c.dx, c.dy - s * 0.075)
      ..lineTo(c.dx + s * 0.055, c.dy)
      ..lineTo(c.dx + s * 0.13, c.dy - s * 0.045)
      ..lineTo(c.dx + s * 0.11, c.dy + s * 0.055)
      ..close();
    canvas.drawPath(crown, Paint()..color = const Color(0xFFFFC800));
  }

  void _drawShades(Canvas canvas, double s, Offset vc) {
    for (final dx in [-s * 0.084, s * 0.084]) {
      final lens = RRect.fromRectAndRadius(
        Rect.fromCenter(
          center: Offset(vc.dx + dx, vc.dy - s * 0.004),
          width: s * 0.16,
          height: s * 0.10,
        ),
        Radius.circular(s * 0.026),
      );
      canvas.drawRRect(lens, Paint()..color = const Color(0xFF15191E));
      canvas.drawRRect(
        lens,
        Paint()
          ..color = CactusColors.lime
          ..style = PaintingStyle.stroke
          ..strokeWidth = s * 0.013,
      );
    }
    canvas.drawLine(
      Offset(vc.dx - s * 0.01, vc.dy - s * 0.02),
      Offset(vc.dx + s * 0.01, vc.dy - s * 0.02),
      Paint()
        ..color = CactusColors.lime
        ..strokeWidth = s * 0.014,
    );
  }

  void _drawCleanProps(Canvas canvas, double s) {
    switch (mood) {
      case CactusMood.detective:
        final mc = Offset(s * 0.29, s * 0.08 + 0.012 * s * math.sin(phase));
        canvas.drawLine(
          mc + Offset(-s * 0.035, s * 0.048),
          mc + Offset(-s * 0.075, s * 0.11),
          Paint()
            ..color = const Color(0xFF475569)
            ..strokeWidth = s * 0.026
            ..strokeCap = StrokeCap.round,
        );
        canvas.drawCircle(
          mc,
          s * 0.068,
          Paint()..color = const Color(0xFF38BDF8).withValues(alpha: 0.35),
        );
        canvas.drawCircle(
          mc,
          s * 0.068,
          Paint()
            ..color = const Color(0xFFE2E8F0)
            ..style = PaintingStyle.stroke
            ..strokeWidth = s * 0.020,
        );

      case CactusMood.shield:
        final sc = Offset(s * 0.20, s * 0.16);
        final sh = Path()
          ..moveTo(sc.dx, sc.dy - s * 0.10)
          ..lineTo(sc.dx + s * 0.10, sc.dy - s * 0.06)
          ..lineTo(sc.dx + s * 0.09, sc.dy + s * 0.05)
          ..quadraticBezierTo(
            sc.dx + s * 0.07,
            sc.dy + s * 0.13,
            sc.dx,
            sc.dy + s * 0.16,
          )
          ..quadraticBezierTo(
            sc.dx - s * 0.07,
            sc.dy + s * 0.13,
            sc.dx - s * 0.09,
            sc.dy + s * 0.05,
          )
          ..lineTo(sc.dx - s * 0.10, sc.dy - s * 0.06)
          ..close();
        canvas.drawPath(sh, Paint()..color = const Color(0xFF2E7D0B));
        canvas.drawPath(
          sh,
          Paint()
            ..color = CactusColors.lime
            ..style = PaintingStyle.stroke
            ..strokeWidth = s * 0.020,
        );

      case CactusMood.trophy:
        // Held cleanly on the LEFT raised hand so it never touches the right antenna!
        final tc = Offset(-s * 0.27, -s * 0.14);
        canvas.drawRRect(
          RRect.fromRectAndCorners(
            Rect.fromCenter(center: tc, width: s * 0.125, height: s * 0.115),
            bottomLeft: Radius.circular(s * 0.055),
            bottomRight: Radius.circular(s * 0.055),
          ),
          Paint()..color = const Color(0xFFFFC800),
        );
        canvas.drawRect(
          Rect.fromCenter(
            center: tc + Offset(0, s * 0.075),
            width: s * 0.075,
            height: s * 0.024,
          ),
          Paint()..color = const Color(0xFFD99B00),
        );

      case CactusMood.idea:
        final bc = Offset(-s * 0.27, -s * 0.18 + s * 0.014 * math.sin(phase * 2));
        canvas.drawCircle(
          bc,
          s * 0.048,
          Paint()..color = const Color(0xFFFFC800),
        );

      case CactusMood.love:
        _drawHeart(
          canvas,
          Offset(0, s * 0.15),
          s * (0.085 + 0.008 * math.sin(phase * 2)),
          const Color(0xFFFF66A3),
        );

      default:
        break;
    }
  }

  void _drawHeart(Canvas canvas, Offset c, double r, Color color) {
    final p = Path()
      ..moveTo(c.dx, c.dy + r * 0.75)
      ..cubicTo(
        c.dx - r * 1.2,
        c.dy + r * 0.1,
        c.dx - r * 0.9,
        c.dy - r * 0.9,
        c.dx,
        c.dy - r * 0.3,
      )
      ..cubicTo(
        c.dx + r * 0.9,
        c.dy - r * 0.9,
        c.dx + r * 1.2,
        c.dy + r * 0.1,
        c.dx,
        c.dy + r * 0.75,
      );
    canvas.drawPath(p, Paint()..color = color);
  }

  void _drawMiniCactusGlyph(Canvas canvas, Offset c, double h) {
    final p = Paint()
      ..color = const Color(0xFF9DF822)
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = h * 0.22;
    canvas.drawLine(
      Offset(c.dx, c.dy - h * 0.40),
      Offset(c.dx, c.dy + h * 0.40),
      p,
    );
    final arms = Path()
      ..moveTo(c.dx - h * 0.28, c.dy - h * 0.12)
      ..lineTo(c.dx - h * 0.28, c.dy + h * 0.08)
      ..lineTo(c.dx, c.dy + h * 0.08)
      ..moveTo(c.dx + h * 0.28, c.dy - h * 0.18)
      ..lineTo(c.dx + h * 0.28, c.dy + h * 0.02)
      ..lineTo(c.dx, c.dy + h * 0.02);
    canvas.drawPath(arms, p);
  }

  @override
  bool shouldRepaint(covariant _CactusRobotPainter old) =>
      old.phase != phase ||
      old.mood != mood ||
      old.jumpBoost != jumpBoost ||
      old.scaleX != scaleX;
}
