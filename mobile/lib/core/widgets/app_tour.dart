import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../l10n/strings.dart';
import '../state/app_providers.dart';
import '../theme/cactus_theme.dart';

/// Widgets the first-run tour points at. Screens wrap the matching widget in a KeyedSubtree.
class TourKeys {
  static final daily = GlobalKey(debugLabel: 'tour_daily');
  static final cases = GlobalKey(debugLabel: 'tour_cases');
  static final reputation = GlobalKey(debugLabel: 'tour_reputation');
  static final profile = GlobalKey(debugLabel: 'tour_profile');
  static final navRankings = GlobalKey(debugLabel: 'tour_nav_rankings');
  static final navPet = GlobalKey(debugLabel: 'tour_nav_pet');
  static final navArena = GlobalKey(debugLabel: 'tour_nav_arena');

  /// Home's list. The tour jumps it to the top first, because the list drops widgets
  /// that are scrolled far off screen.
  static final homeScroll = ScrollController();
}

class _TourStep {
  final GlobalKey? target;
  final String id;
  const _TourStep(this.id, [this.target]);
}

final _steps = [
  // Top-to-bottom order of the Home screen, so the list only ever scrolls down.
  const _TourStep('welcome'),
  _TourStep('profile', TourKeys.profile),
  _TourStep('reputation', TourKeys.reputation),
  _TourStep('daily', TourKeys.daily),
  _TourStep('cases', TourKeys.cases),
  _TourStep('rankings', TourKeys.navRankings),
  _TourStep('pet', TourKeys.navPet),
  _TourStep('arena', TourKeys.navArena),
];

bool _tourOpen = false;

String _seenKey(WidgetRef ref) {
  final id = ref.read(authProvider).user?['id']?.toString() ?? 'guest';
  return 'cactus_tour_seen_$id';
}

/// Shows the tour once per account (after the first login on this device).
/// Pass [force] to replay it, e.g. from Settings.
Future<void> maybeShowAppTour(BuildContext context, WidgetRef ref, {bool force = false}) async {
  if (_tourOpen) return;
  final prefs = await SharedPreferences.getInstance();
  final key = _seenKey(ref);
  if (!force && prefs.getBool(key) == true) return;
  if (!context.mounted) return;
  _tourOpen = true;
  await prefs.setBool(key, true);
  if (!context.mounted) {
    _tourOpen = false;
    return;
  }

  final overlay = Overlay.of(context, rootOverlay: true);
  late OverlayEntry entry;
  entry = OverlayEntry(
    builder: (_) => _AppTour(
      lang: ref.read(localeProvider),
      onDone: () {
        entry.remove();
        _tourOpen = false;
      },
    ),
  );
  overlay.insert(entry);
}

class _AppTour extends StatefulWidget {
  final String lang;
  final VoidCallback onDone;

  const _AppTour({required this.lang, required this.onDone});

  @override
  State<_AppTour> createState() => _AppTourState();
}

class _AppTourState extends State<_AppTour> with WidgetsBindingObserver {
  late final List<_TourStep> _active;
  int _index = 0;
  Rect? _rect;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    if (TourKeys.homeScroll.hasClients) TourKeys.homeScroll.jumpTo(0);
    // Skip steps whose widget is not on screen (e.g. no daily case today).
    _active = _steps.where((s) => s.target == null || s.target!.currentContext != null).toList();
    WidgetsBinding.instance.addPostFrameCallback((_) => _goTo(0));
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  // Window resized or rotated: re-measure the highlighted widget after layout.
  @override
  void didChangeMetrics() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) setState(() => _rect = _measure(_active[_index].target));
    });
  }

  Future<void> _goTo(int i) async {
    if (i >= _active.length) {
      widget.onDone();
      return;
    }
    final target = _active[i].target;
    final ctx = target?.currentContext;
    if (target != null && (ctx == null || !ctx.mounted)) {
      return _goTo(i + 1); // widget went away (e.g. list rebuilt): skip the step
    }
    if (ctx != null) {
      try {
        // Jump (no animation) so the measured rect is final on the next frame.
        await Scrollable.ensureVisible(ctx, alignment: 0.35);
      } catch (_) {}
      await WidgetsBinding.instance.endOfFrame;
    }
    if (!mounted) return;
    setState(() {
      _index = i;
      _rect = _measure(_active[i].target);
    });
  }

  Rect? _measure(GlobalKey? key) {
    final box = key?.currentContext?.findRenderObject();
    if (box is! RenderBox || !box.hasSize || !box.attached) return null;
    final topLeft = box.localToGlobal(Offset.zero);
    return (topLeft & box.size).inflate(6);
  }

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final step = _active[_index];
    final last = _index == _active.length - 1;
    final size = MediaQuery.of(context).size;
    final rect = _rect;

    const cardMaxWidth = 420.0;
    final cardLeft = ((size.width - cardMaxWidth) / 2).clamp(20.0, double.infinity);

    Widget card = Container(
      constraints: const BoxConstraints(maxWidth: cardMaxWidth),
      padding: const EdgeInsets.fromLTRB(20, 18, 20, 16),
      decoration: BoxDecoration(
        color: pal.surface1,
        borderRadius: BorderRadius.circular(24),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              for (var d = 0; d < _active.length; d++)
                AnimatedContainer(
                  duration: const Duration(milliseconds: 200),
                  margin: const EdgeInsets.only(right: 5),
                  width: d == _index ? 18 : 6,
                  height: 6,
                  decoration: BoxDecoration(
                    color: d == _index ? CactusColors.lime : pal.surface3,
                    borderRadius: BorderRadius.circular(99),
                  ),
                ),
            ],
          ),
          const SizedBox(height: 14),
          Text(
            S.tr(widget.lang, 'tour_${step.id}_title'),
            style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w800, height: 1.2),
          ),
          const SizedBox(height: 6),
          Text(
            S.tr(widget.lang, 'tour_${step.id}_body'),
            style: TextStyle(fontSize: 14.5, height: 1.4, color: pal.inkSecondary),
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              if (!last)
                TextButton(
                  onPressed: widget.onDone,
                  style: TextButton.styleFrom(foregroundColor: pal.inkMuted),
                  child: Text(S.tr(widget.lang, 'tour_skip')),
                ),
              const Spacer(),
              FilledButton(
                onPressed: () => _goTo(_index + 1),
                style: FilledButton.styleFrom(
                  backgroundColor: CactusColors.lime,
                  foregroundColor: const Color(0xFF10171A),
                  padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 12),
                  shape: const StadiumBorder(),
                  textStyle: const TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                ),
                child: Text(S.tr(widget.lang, last ? 'tour_finish' : 'tour_next')),
              ),
            ],
          ),
        ],
      ),
    );

    // Card goes on the side of the highlight with more room; centered when nothing is highlighted.
    final Widget positionedCard;
    if (rect == null) {
      positionedCard = Positioned.fill(
        child: Center(
          child: Padding(padding: const EdgeInsets.symmetric(horizontal: 20), child: card),
        ),
      );
    } else if (rect.center.dy > size.height / 2) {
      positionedCard = Positioned(
        left: cardLeft,
        right: cardLeft,
        bottom: size.height - rect.top + 14,
        child: card,
      );
    } else {
      positionedCard = Positioned(
        left: cardLeft,
        right: cardLeft,
        top: rect.bottom + 14,
        child: card,
      );
    }

    return Material(
      type: MaterialType.transparency,
      child: Stack(
        children: [
          // Dimmed backdrop with a hole over the highlighted widget. It swallows taps.
          Positioned.fill(
            child: GestureDetector(
              behavior: HitTestBehavior.opaque,
              onTap: () {},
              // Never animate to/from null: a zero-size hole in the middle stands for "no highlight".
              child: TweenAnimationBuilder<Rect?>(
                tween: RectTween(
                  begin: rect ?? Rect.fromCenter(center: size.center(Offset.zero), width: 0, height: 0),
                  end: rect ?? Rect.fromCenter(center: size.center(Offset.zero), width: 0, height: 0),
                ),
                duration: const Duration(milliseconds: 260),
                curve: Curves.easeOut,
                builder: (_, r, _) => CustomPaint(painter: _HolePainter(r)),
              ),
            ),
          ),
          if (rect != null)
            Positioned.fromRect(
              rect: rect,
              child: IgnorePointer(
                child: Container(
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(22),
                    border: Border.all(color: CactusColors.lime, width: 2),
                  ),
                ),
              ),
            ),
          positionedCard,
        ],
      ),
    );
  }
}

class _HolePainter extends CustomPainter {
  final Rect? hole;
  _HolePainter(this.hole);

  @override
  void paint(Canvas canvas, Size size) {
    final dim = Paint()..color = Colors.black.withValues(alpha: 0.62);
    final full = Path()..addRect(Offset.zero & size);
    if (hole == null || hole!.isEmpty) {
      canvas.drawPath(full, dim);
      return;
    }
    final cut = Path()..addRRect(RRect.fromRectAndRadius(hole!, const Radius.circular(22)));
    canvas.drawPath(Path.combine(PathOperation.difference, full, cut), dim);
  }

  @override
  bool shouldRepaint(_HolePainter old) => old.hole != hole;
}
