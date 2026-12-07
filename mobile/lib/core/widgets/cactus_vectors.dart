import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../theme/cactus_theme.dart';

/// Crisp geometric hexagonal Cyber-Shield brand mark (zero raster images).
class CactusBrandMark extends StatelessWidget {
  final double size;
  const CactusBrandMark({super.key, this.size = 36});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return SizedBox(
      width: size,
      height: size,
      child: CustomPaint(
        painter: _BrandShieldPainter(
          bg: pal.isDark ? const Color(0xFF1A2212) : const Color(0xFF141812),
          stroke: CactusColors.lime,
        ),
      ),
    );
  }
}

class _BrandShieldPainter extends CustomPainter {
  final Color bg;
  final Color stroke;
  _BrandShieldPainter({required this.bg, required this.stroke});

  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width;
    final h = size.height;
    final r = RRect.fromRectAndRadius(Offset.zero & size, Radius.circular(w * 0.30));
    canvas.drawRRect(r, Paint()..color = bg);
    canvas.drawRRect(
      r.deflate(0.75),
      Paint()
        ..color = stroke.withValues(alpha: 0.38)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.2,
    );

    final shield = Path()
      ..moveTo(w * 0.50, h * 0.19)
      ..lineTo(w * 0.76, h * 0.29)
      ..lineTo(w * 0.76, h * 0.52)
      ..quadraticBezierTo(w * 0.76, h * 0.72, w * 0.50, h * 0.82)
      ..quadraticBezierTo(w * 0.24, h * 0.72, w * 0.24, h * 0.52)
      ..lineTo(w * 0.24, h * 0.29)
      ..close();

    canvas.drawPath(
      shield,
      Paint()
        ..color = stroke.withValues(alpha: 0.14)
        ..style = PaintingStyle.fill,
    );
    canvas.drawPath(
      shield,
      Paint()
        ..color = stroke
        ..style = PaintingStyle.stroke
        ..strokeWidth = w * 0.055
        ..strokeJoin = StrokeJoin.round,
    );

    final check = Path()
      ..moveTo(w * 0.39, h * 0.51)
      ..lineTo(w * 0.47, h * 0.59)
      ..lineTo(w * 0.62, h * 0.42);
    canvas.drawPath(
      check,
      Paint()
        ..color = stroke
        ..style = PaintingStyle.stroke
        ..strokeWidth = w * 0.058
        ..strokeCap = StrokeCap.round
        ..strokeJoin = StrokeJoin.round,
    );
  }

  @override
  bool shouldRepaint(covariant _BrandShieldPainter old) =>
      old.bg != bg || old.stroke != stroke;
}

/// Deterministic crisp vector cyber-agent avatar (replaces AI cartoon PNGs).
class CactusAgentAvatar extends StatelessWidget {
  final String? seed;
  final String? label;
  final double size;

  const CactusAgentAvatar({
    super.key,
    this.seed,
    this.label,
    this.size = 56,
  });

  static const _accents = [
    Color(0xFFCCF33F),
    Color(0xFF38BDF8),
    Color(0xFFA855F7),
    Color(0xFFFBBF24),
    Color(0xFF22E568),
    Color(0xFFF43F5E),
  ];

  static const _icons = [
    LucideIcons.shieldCheck,
    LucideIcons.radar,
    LucideIcons.scanEye,
    LucideIcons.fingerprintPattern,
    LucideIcons.terminal,
    LucideIcons.lockKeyhole,
  ];

  @override
  Widget build(BuildContext context) {
    final raw = (seed ?? label ?? 'agent').trim();
    final hash = raw.codeUnits.fold<int>(17, (acc, c) => (acc * 31 + c) & 0x7fffffff);
    final accent = _accents[hash % _accents.length];
    final icon = _icons[hash % _icons.length];

    String initials = '';
    if (label != null && label!.trim().isNotEmpty) {
      final parts = label!.trim().split(RegExp(r'[\s_.-]+')).where((p) => p.isNotEmpty).toList();
      if (parts.length >= 2) {
        initials = '${parts[0][0]}${parts[1][0]}'.toUpperCase();
      } else if (parts.isNotEmpty) {
        initials = parts[0].substring(0, math.min(2, parts[0].length)).toUpperCase();
      }
    }

    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            Color.lerp(const Color(0xFF171A20), accent, 0.22)!,
            const Color(0xFF101216),
          ],
        ),
      ),
      child: CustomPaint(
        painter: _AvatarGridPainter(accent: accent),
        child: Center(
          child: initials.isNotEmpty && size >= 44
              ? Text(
                  initials,
                  style: CactusTheme.mono(
                    size: size * 0.31,
                    weight: FontWeight.w800,
                    color: accent,
                  ),
                )
              : Icon(icon, size: size * 0.44, color: accent),
        ),
      ),
    );
  }
}

class _AvatarGridPainter extends CustomPainter {
  final Color accent;
  _AvatarGridPainter({required this.accent});

  @override
  void paint(Canvas canvas, Size size) {
    final c = (Offset.zero & size).center;
    final r = size.width / 2;
    canvas.drawCircle(
      c,
      r * 0.74,
      Paint()
        ..color = accent.withValues(alpha: 0.14)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1,
    );
  }

  @override
  bool shouldRepaint(covariant _AvatarGridPainter old) => old.accent != accent;
}

/// Crisp vector Channel Badge for Mail, Voice Line, Wire Transfer, Official Document.
class CactusChannelBadge extends StatelessWidget {
  final String channel;
  final double size;

  const CactusChannelBadge({
    super.key,
    required this.channel,
    this.size = 48,
  });

  @override
  Widget build(BuildContext context) {
    final (IconData icon, Color color) = switch (channel) {
      'phishing' => (LucideIcons.mailWarning, CactusColors.lime),
      'phone_call' => (LucideIcons.phoneIncoming, const Color(0xFF38BDF8)),
      'transaction' => (LucideIcons.arrowLeftRight, const Color(0xFFFBBF24)),
      'document' => (LucideIcons.fileCheck2, const Color(0xFFA855F7)),
      _ => (LucideIcons.shieldAlert, CactusColors.lime),
    };

    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.14),
        borderRadius: BorderRadius.circular(size * 0.32),
        border: Border.all(color: color.withValues(alpha: 0.34), width: 1),
      ),
      alignment: Alignment.center,
      child: Icon(icon, size: size * 0.46, color: color),
    );
  }
}

/// Crisp Vector Trophy Emblem (replaces raster trophy_cup_3d.png).
class CactusTrophyVector extends StatelessWidget {
  final double size;
  final Color? accent;

  const CactusTrophyVector({super.key, this.size = 64, this.accent});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final raw = accent ?? CactusColors.lime;
    final col = (!pal.isDark && raw == CactusColors.lime) ? CactusColors.limeDeepInk : raw;
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        gradient: RadialGradient(
          colors: [
            raw.withValues(alpha: 0.24),
            raw.withValues(alpha: 0.04),
          ],
        ),
        border: Border.all(color: col.withValues(alpha: 0.38), width: 1.2),
      ),
      alignment: Alignment.center,
      child: Icon(LucideIcons.trophy, size: size * 0.46, color: col),
    );
  }
}

/// Crisp Radar Shield Hero Vector for Daily Investigation Card (replaces hero_shield_3d.png).
class CactusHeroRadarVector extends StatelessWidget {
  final double size;
  final bool completed;

  const CactusHeroRadarVector({
    super.key,
    this.size = 86,
    this.completed = false,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final ringCol = pal.accentInk;
    return SizedBox(
      width: size,
      height: size,
      child: CustomPaint(
        painter: _RadarSweepPainter(color: ringCol),
        child: Center(
          child: Container(
            width: size * 0.50,
            height: size * 0.50,
            decoration: BoxDecoration(
              color: CactusColors.lime,
              borderRadius: BorderRadius.circular(size * 0.16),
              boxShadow: [
                BoxShadow(
                  color: CactusColors.lime.withValues(alpha: 0.35),
                  blurRadius: 14,
                ),
              ],
            ),
            child: Icon(
              completed ? LucideIcons.shieldCheck : LucideIcons.scanSearch,
              size: size * 0.25,
              color: const Color(0xFF0E1109),
            ),
          ),
        ),
      ),
    );
  }
}

class _RadarSweepPainter extends CustomPainter {
  final Color color;
  _RadarSweepPainter({required this.color});

  @override
  void paint(Canvas canvas, Size size) {
    final c = (Offset.zero & size).center;
    final r = size.width / 2 - 2;

    for (final factor in [1.0, 0.72]) {
      canvas.drawCircle(
        c,
        r * factor,
        Paint()
          ..color = color.withValues(alpha: factor == 1.0 ? 0.28 : 0.18)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.2,
      );
    }

    canvas.drawArc(
      Rect.fromCircle(center: c, radius: r),
      -math.pi * 0.65,
      math.pi * 0.75,
      false,
      Paint()
        ..color = color
        ..style = PaintingStyle.stroke
        ..strokeCap = StrokeCap.round
        ..strokeWidth = 2.2,
    );
  }

  @override
  bool shouldRepaint(covariant _RadarSweepPainter old) => old.color != color;
}

/// Crisp Live SIP Voice Waveform Badge for the Hub Live Call Bento Card.
class CactusVoiceWaveBadge extends StatelessWidget {
  const CactusVoiceWaveBadge({super.key});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    const bars = [12.0, 22.0, 30.0, 18.0, 26.0, 14.0];
    return Row(
      children: [
        Container(
          width: 42,
          height: 42,
          decoration: const BoxDecoration(
            color: CactusColors.lime,
            shape: BoxShape.circle,
          ),
          child: const Icon(
            LucideIcons.phoneCall,
            size: 18,
            color: Color(0xFF0E1109),
          ),
        ),
        const SizedBox(width: 10),
        Row(
          children: List.generate(bars.length, (i) {
            final hi = i == 1 || i == 2 || i == 4;
            return Container(
              width: 3.5,
              height: bars[i],
              margin: const EdgeInsets.only(right: 3),
              decoration: BoxDecoration(
                color: hi ? pal.accentInk : pal.inkMuted.withValues(alpha: 0.35),
                borderRadius: BorderRadius.circular(99),
              ),
            );
          }),
        ),
      ],
    );
  }
}

/// Crisp Vector Dossier Archive Badge (replaces tokens_xp_3d.png).
class CactusArchiveBadge extends StatelessWidget {
  final double size;
  const CactusArchiveBadge({super.key, this.size = 56});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        color: pal.accentSubtle,
        borderRadius: BorderRadius.circular(size * 0.32),
        border: Border.all(color: pal.accentInk.withValues(alpha: 0.35)),
      ),
      alignment: Alignment.center,
      child: Icon(
        LucideIcons.folderKanban,
        size: size * 0.45,
        color: pal.accentInk,
      ),
    );
  }
}

/// 3 Custom Vector Cyber Scenes for the First-Launch Onboarding Carousel.
class CactusOnboardingVisual extends StatelessWidget {
  final int slideIndex;
  final String lang;

  const CactusOnboardingVisual({
    super.key,
    required this.slideIndex,
    required this.lang,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return switch (slideIndex) {
      0 => _ForensicsSceneCard(pal: pal, lang: lang),
      1 => _VoiceDefenseSceneCard(pal: pal, lang: lang),
      _ => _ProgressionArenaSceneCard(pal: pal, lang: lang),
    };
  }
}

class _ForensicsSceneCard extends StatelessWidget {
  final CactusPalette pal;
  final String lang;
  const _ForensicsSceneCard({required this.pal, required this.lang});

  @override
  Widget build(BuildContext context) {
    final spfLabel = lang == 'ru'
        ? 'SPF: ПОДМЕНА ДОМЕНА'
        : (lang == 'en' ? 'SPF: SPOOFED DOMAIN' : 'SPF: SOXTA DOMEN');
    final wireLabel = lang == 'ru'
        ? 'SWIFT • ПРОВЕРКА СЧЕТА'
        : (lang == 'en' ? 'SWIFT • IBAN AUDIT' : 'SWIFT • HISOB TEKSHIRUVI');

    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: pal.surface1,
        borderRadius: BorderRadius.circular(26),
        border: Border.all(color: pal.border),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          // Simulated suspicious email header row
          Container(
            padding: const EdgeInsets.all(13),
            decoration: BoxDecoration(
              color: pal.surface2,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: CactusColors.danger.withValues(alpha: 0.45)),
            ),
            child: Row(
              children: [
                const CactusChannelBadge(channel: 'phishing', size: 40),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'security@kapital-verif.com',
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: CactusTheme.mono(
                          size: 12,
                          weight: FontWeight.w700,
                          color: pal.inkPrimary,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2.5),
                        decoration: BoxDecoration(
                          color: CactusColors.danger.withValues(alpha: 0.14),
                          borderRadius: BorderRadius.circular(6),
                        ),
                        child: Text(
                          spfLabel,
                          style: CactusTheme.mono(
                            size: 10,
                            weight: FontWeight.w800,
                            color: CactusColors.danger,
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
                const Icon(LucideIcons.scanSearch, size: 18, color: CactusColors.danger),
              ],
            ),
          ),
          const SizedBox(height: 10),
          // Simulated verified transfer check row
          Container(
            padding: const EdgeInsets.all(13),
            decoration: BoxDecoration(
              color: pal.accentTint,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: pal.accentInk.withValues(alpha: 0.40)),
            ),
            child: Row(
              children: [
                const CactusChannelBadge(channel: 'transaction', size: 40),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'UZS 48,500,000',
                        style: CactusTheme.mono(
                          size: 13.5,
                          weight: FontWeight.w800,
                          color: pal.inkPrimary,
                        ),
                      ),
                      const SizedBox(height: 3),
                      Text(
                        wireLabel,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: CactusTheme.mono(
                          size: 10.5,
                          weight: FontWeight.w700,
                          color: pal.accentInk,
                        ),
                      ),
                    ],
                  ),
                ),
                Icon(LucideIcons.shieldCheck, size: 19, color: pal.accentInk),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _VoiceDefenseSceneCard extends StatelessWidget {
  final CactusPalette pal;
  final String lang;
  const _VoiceDefenseSceneCard({required this.pal, required this.lang});

  @override
  Widget build(BuildContext context) {
    final tag = lang == 'ru'
        ? 'ГОЛОСОВОЙ СИМУЛЯТОР • SIP'
        : (lang == 'en' ? 'LIVE VOICE SIMULATOR • SIP' : 'JONLI OVOZLI HIMOYA • SIP');
    const heights = [10.0, 22.0, 30.0, 16.0, 34.0, 26.0, 14.0, 28.0, 36.0, 18.0, 24.0, 12.0];

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 20),
      decoration: BoxDecoration(
        color: pal.surface1,
        borderRadius: BorderRadius.circular(26),
        border: Border.all(color: pal.border),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Row(
            children: [
              const CactusChannelBadge(channel: 'phone_call', size: 42),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '+998 71 ••• •• 09',
                      style: CactusTheme.mono(
                        size: 14,
                        weight: FontWeight.w800,
                        color: pal.inkPrimary,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      tag,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: CactusTheme.mono(
                        size: 10.5,
                        weight: FontWeight.w700,
                        color: pal.accentInk,
                      ),
                    ),
                  ],
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 5),
                decoration: BoxDecoration(
                  color: pal.accentSubtle,
                  borderRadius: BorderRadius.circular(99),
                ),
                child: Text(
                  '00:42',
                  style: CactusTheme.mono(
                    size: 11.5,
                    weight: FontWeight.w800,
                    color: pal.accentInk,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 18),
          Container(
            padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 12),
            decoration: BoxDecoration(
              color: pal.surface2,
              borderRadius: BorderRadius.circular(18),
            ),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: List.generate(heights.length, (i) {
                final highlight = i >= 3 && i <= 8;
                return Container(
                  width: 5,
                  height: heights[i],
                  margin: const EdgeInsets.symmetric(horizontal: 3.5),
                  decoration: BoxDecoration(
                    color: highlight ? CactusColors.lime : pal.inkMuted.withValues(alpha: 0.38),
                    borderRadius: BorderRadius.circular(99),
                  ),
                );
              }),
            ),
          ),
        ],
      ),
    );
  }
}

class _ProgressionArenaSceneCard extends StatelessWidget {
  final CactusPalette pal;
  final String lang;
  const _ProgressionArenaSceneCard({required this.pal, required this.lang});

  @override
  Widget build(BuildContext context) {
    final stats = lang == 'ru'
        ? [
            ('ВНИМАНИЕ', 42, CactusColors.statAwareness),
            ('ИНТУИЦИЯ', 36, CactusColors.statIntuition),
            ('СКОРОСТЬ', 39, CactusColors.statSpeed),
            ('СТОЙКОСТЬ', 45, CactusColors.statResilience),
          ]
        : (lang == 'en'
            ? [
                ('AWARENESS', 42, CactusColors.statAwareness),
                ('INTUITION', 36, CactusColors.statIntuition),
                ('SPEED', 39, CactusColors.statSpeed),
                ('RESILIENCE', 45, CactusColors.statResilience),
              ]
            : [
                ('ZIYRAKLIK', 42, CactusColors.statAwareness),
                ('SEZGI', 36, CactusColors.statIntuition),
                ('TEZLIK', 39, CactusColors.statSpeed),
                ('MATONAT', 45, CactusColors.statResilience),
              ]);

    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: pal.surface1,
        borderRadius: BorderRadius.circular(26),
        border: Border.all(color: pal.border),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Row(
            children: [
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
                decoration: BoxDecoration(
                  color: pal.accentSubtle,
                  borderRadius: BorderRadius.circular(99),
                ),
                child: Text(
                  'ELO 1,480 • LV. 24',
                  style: CactusTheme.mono(
                    size: 11,
                    weight: FontWeight.w800,
                    color: pal.accentInk,
                  ),
                ),
              ),
              const Spacer(),
              Icon(LucideIcons.trophy, size: 18, color: pal.accentInk),
            ],
          ),
          const SizedBox(height: 14),
          ...stats.map((s) {
            final barColor = (!pal.isDark && s.$3 == CactusColors.lime)
                ? CactusColors.limeDeepInk
                : s.$3;
            return Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: Row(
                children: [
                  SizedBox(
                    width: 84,
                    child: Text(
                      s.$1,
                      style: CactusTheme.mono(
                        size: 10,
                        weight: FontWeight.w700,
                        color: pal.inkSecondary,
                      ),
                    ),
                  ),
                  Expanded(
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(99),
                      child: LinearProgressIndicator(
                        minHeight: 6.5,
                        value: s.$2 / 50.0,
                        backgroundColor: pal.surface2,
                        valueColor: AlwaysStoppedAnimation(barColor),
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Text(
                    '${s.$2}',
                    style: CactusTheme.mono(
                      size: 11,
                      weight: FontWeight.w800,
                      color: pal.inkPrimary,
                    ),
                  ),
                ],
              ),
            );
          }),
        ],
      ),
    );
  }
}
