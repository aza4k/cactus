import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_mascot.dart';
import '../../core/widgets/duo_widgets.dart';
import 'auth_form_screen.dart';

/// Welcome Screen in Dark-Lime Cyber Palette with Live-Animated "Cactus" Pet.
class WelcomeAuthScreen extends ConsumerStatefulWidget {
  const WelcomeAuthScreen({super.key});

  @override
  ConsumerState<WelcomeAuthScreen> createState() => _WelcomeAuthScreenState();
}

class _WelcomeAuthScreenState extends ConsumerState<WelcomeAuthScreen> {
  static const _showcaseMoods = [
    CactusMood.wave,
    CactusMood.detective,
    CactusMood.cool,
    CactusMood.jump,
    CactusMood.crown,
  ];

  int _moodIdx = 0;

  void _cyclePetMood() {
    setState(() {
      _moodIdx = (_moodIdx + 1) % _showcaseMoods.length;
    });
  }

  void _openAuth(BuildContext context, {required bool isRegister}) {
    ref.read(authProvider.notifier).clearError();
    Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) => AuthFormScreen(initialRegister: isRegister),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);
    final auth = ref.watch(authProvider);
    final pal = CactusPalette.of(context);

    final petMessages = [
      S.tr(lang, 'pet_hi_1'),
      S.tr(lang, 'pet_hi_2'),
      S.tr(lang, 'pet_hi_3'),
    ];
    final currentBubble = petMessages[_moodIdx % petMessages.length];

    return Scaffold(
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 460),
            child: Padding(
              padding: const EdgeInsets.fromLTRB(22, 14, 22, 16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  // 1. Clean Top Bar: Wordmark + Language Pills
                  Row(
                    children: [
                      const Icon(
                        LucideIcons.sprout,
                        size: 24,
                        color: CactusColors.lime,
                      ),
                      const SizedBox(width: 8),
                      Text(
                        'CACTUS',
                        style: TextStyle(
                          fontSize: 20,
                          fontWeight: FontWeight.w900,
                          letterSpacing: -0.4,
                          color: pal.accentInk,
                        ),
                      ),
                      const Spacer(),
                      Container(
                        padding: const EdgeInsets.all(3),
                        decoration: BoxDecoration(
                          color: pal.surface1,
                          borderRadius: BorderRadius.circular(99),
                          border: Border.all(color: pal.border),
                        ),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: ['uz', 'ru', 'en'].map((c) {
                            final active = lang == c;
                            return GestureDetector(
                              onTap: () =>
                                  ref.read(localeProvider.notifier).setLang(c),
                              child: AnimatedContainer(
                                duration: const Duration(milliseconds: 160),
                                padding: const EdgeInsets.symmetric(
                                  horizontal: 10,
                                  vertical: 5,
                                ),
                                decoration: BoxDecoration(
                                  color: active
                                      ? CactusColors.lime
                                      : Colors.transparent,
                                  borderRadius: BorderRadius.circular(99),
                                ),
                                child: Text(
                                  c.toUpperCase(),
                                  style: TextStyle(
                                    fontSize: 11,
                                    fontWeight: FontWeight.w800,
                                    color: active
                                        ? const Color(0xFF0E1109)
                                        : pal.inkSecondary,
                                  ),
                                ),
                              ),
                            );
                          }).toList(),
                        ),
                      ),
                    ],
                  ),

                  // 2. Center Mascot Stage + Speech Bubble + Bold Headline
                  Expanded(
                    child: LayoutBuilder(
                      builder: (context, box) {
                        return SingleChildScrollView(
                          physics: const BouncingScrollPhysics(),
                          child: ConstrainedBox(
                            constraints: BoxConstraints(minHeight: box.maxHeight),
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                // Speech Bubble above Cactus
                                AnimatedSwitcher(
                                  duration: const Duration(milliseconds: 220),
                                  child: Container(
                                    key: ValueKey('bubble_$_moodIdx$lang'),
                                    padding: const EdgeInsets.symmetric(
                                      horizontal: 16,
                                      vertical: 11,
                                    ),
                                    decoration: BoxDecoration(
                                      color: pal.surface1,
                                      borderRadius: BorderRadius.circular(18),
                                      border: Border.all(
                                        color: pal.border,
                                        width: 1.8,
                                      ),
                                    ),
                                    child: Text(
                                      currentBubble,
                                      textAlign: TextAlign.center,
                                      style: TextStyle(
                                        fontSize: 13.5,
                                        fontWeight: FontWeight.w700,
                                        color: pal.inkPrimary,
                                      ),
                                    ),
                                  ),
                                ),
                                CustomPaint(
                                  size: const Size(18, 9),
                                  painter: _DownTrianglePainter(
                                    fill: pal.surface1,
                                    stroke: pal.border,
                                  ),
                                ),
                                const SizedBox(height: 4),

                                // Live 60FPS Animated Cactus Robot Pet!
                                Stack(
                                  alignment: Alignment.center,
                                  children: [
                                    Container(
                                      width: 210,
                                      height: 210,
                                      decoration: BoxDecoration(
                                        shape: BoxShape.circle,
                                        gradient: RadialGradient(
                                          colors: [
                                            CactusColors.lime
                                                .withValues(alpha: 0.16),
                                            CactusColors.lime
                                                .withValues(alpha: 0.0),
                                          ],
                                        ),
                                      ),
                                    ),
                                    CactusMascot(
                                      mood: _showcaseMoods[_moodIdx],
                                      size: 204,
                                      onTap: _cyclePetMood,
                                    ),
                                  ],
                                ),

                                const SizedBox(height: 16),

                                Text(
                                  S.tr(lang, 'hero_title'),
                                  textAlign: TextAlign.center,
                                  style: const TextStyle(
                                    fontSize: 26,
                                    fontWeight: FontWeight.w900,
                                    height: 1.18,
                                    letterSpacing: -0.6,
                                  ),
                                ),
                                const SizedBox(height: 10),
                                Padding(
                                  padding:
                                      const EdgeInsets.symmetric(horizontal: 10),
                                  child: Text(
                                    S.tr(lang, 'hero_sub'),
                                    textAlign: TextAlign.center,
                                    style: TextStyle(
                                      fontSize: 14.5,
                                      fontWeight: FontWeight.w600,
                                      color: pal.inkSecondary,
                                      height: 1.4,
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          ),
                        );
                      },
                    ),
                  ),

                  if (auth.error != null) ...[
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 14,
                        vertical: 10,
                      ),
                      decoration: BoxDecoration(
                        color: CactusColors.danger.withValues(alpha: 0.12),
                        borderRadius: BorderRadius.circular(14),
                        border: Border.all(
                          color: CactusColors.danger.withValues(alpha: 0.38),
                        ),
                      ),
                      child: Row(
                        children: [
                          const Icon(
                            LucideIcons.circleAlert,
                            size: 16,
                            color: CactusColors.danger,
                          ),
                          const SizedBox(width: 8),
                          Expanded(
                            child: Text(
                              auth.error!,
                              style: const TextStyle(
                                fontSize: 12.5,
                                fontWeight: FontWeight.w600,
                                color: CactusColors.danger,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 12),
                  ],

                  // 3. Tactile 3D Buttons (`GET STARTED` / `I ALREADY HAVE AN ACCOUNT`)
                  DuoButton(
                    label: S.tr(lang, 'start_now'),
                    onPressed: auth.busy
                        ? null
                        : () => _openAuth(context, isRegister: true),
                  ),
                  const SizedBox(height: 12),
                  DuoButton(
                    label: S.tr(lang, 'have_acc_btn'),
                    isPrimary: false,
                    onPressed: auth.busy
                        ? null
                        : () => _openAuth(context, isRegister: false),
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

class _DownTrianglePainter extends CustomPainter {
  final Color fill;
  final Color stroke;
  _DownTrianglePainter({required this.fill, required this.stroke});

  @override
  void paint(Canvas canvas, Size size) {
    final p = Path()
      ..moveTo(0, 0)
      ..lineTo(size.width / 2, size.height)
      ..lineTo(size.width, 0)
      ..close();
    canvas.drawPath(p, Paint()..color = fill);
    canvas.drawPath(
      Path()
        ..moveTo(0, 0)
        ..lineTo(size.width / 2, size.height)
        ..lineTo(size.width, 0),
      Paint()
        ..color = stroke
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.8,
    );
  }

  @override
  bool shouldRepaint(covariant _DownTrianglePainter old) =>
      old.fill != fill || old.stroke != stroke;
}
