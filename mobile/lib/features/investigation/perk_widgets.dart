import 'package:flutter/material.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../../core/l10n/strings.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_widgets.dart';

/// stat colors: green Awareness, purple Intuition, orange Speed, red Resilience.
class StatColors {
  static const awareness = Color(0xFF22C55E);
  static const intuition = Color(0xFFA855F7);
  static const speed = Color(0xFFFF9600);
  static const resilience = Color(0xFFEF4444);

  static Color of(String stat) {
    switch (stat) {
      case 'awareness':
        return awareness;
      case 'intuition':
        return intuition;
      case 'speed':
        return speed;
      case 'resilience':
        return resilience;
      default:
        return CactusColors.lime;
    }
  }

  static IconData icon(String stat) {
    switch (stat) {
      case 'awareness':
        return LucideIcons.eye;
      case 'intuition':
        return LucideIcons.brain;
      case 'speed':
        return LucideIcons.zap;
      case 'resilience':
        return LucideIcons.shield;
      default:
        return LucideIcons.sparkles;
    }
  }
}

/// Resilience Lv.10 "Coercion Highlighter": urgency / fear phrases in uz, ru, en.
final RegExp _urgencyPattern = RegExp(
  r"(hoziroq|darhol|zudlik|tezroq|shoshiling|bloklan\w*|muzla\w*|jarima\w*|vaqt tugay\w*|soniya\w*|daqiqa ichida"
  r"|срочно|немедленно|прямо сейчас|быстрее|заблокир\w*|блокир\w*|штраф\w*|время истекает|секунд\w*|минут\w*"
  r"|immediately|right now|urgent\w*|asap|hurry|blocked|suspend\w*|frozen|freeze|lock\w*|seconds? left|deadline|penalt\w*)",
  caseSensitive: false,
  unicode: true,
);

/// Renders [text]; when [highlight] is on, urgency language is underlined in red.
Widget urgencyText(
  String text, {
  required bool highlight,
  required TextStyle style,
  TextAlign textAlign = TextAlign.start,
}) {
  if (!highlight) return Text(text, style: style, textAlign: textAlign);
  final spans = <TextSpan>[];
  var last = 0;
  for (final m in _urgencyPattern.allMatches(text)) {
    if (m.start > last) spans.add(TextSpan(text: text.substring(last, m.start)));
    spans.add(
      TextSpan(
        text: m.group(0),
        style: TextStyle(
          color: StatColors.resilience,
          fontWeight: FontWeight.w800,
          decoration: TextDecoration.underline,
          decorationColor: StatColors.resilience,
          backgroundColor: StatColors.resilience.withValues(alpha: 0.10),
        ),
      ),
    );
    last = m.end;
  }
  if (last < text.length) spans.add(TextSpan(text: text.substring(last)));
  return Text.rich(TextSpan(style: style, children: spans), textAlign: textAlign);
}

bool hasUrgencyLanguage(String text) => _urgencyPattern.hasMatch(text);

/// Passive perk signals shown above the workspace (Gut Feeling, Profiler, Sector Alert,
/// Authority Audit, False Urgency Detector, Iron Mind).
class PerkSignalsPanel extends StatelessWidget {
  final String lang;
  final Map<String, dynamic> signals;

  const PerkSignalsPanel({super.key, required this.lang, required this.signals});

  @override
  Widget build(BuildContext context) {
    final items = <Widget>[];
    final gut = signals['gut_feeling']?.toString() ?? '';
    final profiler = signals['profiler_card']?.toString() ?? '';
    final sector = signals['attention_sector']?.toString() ?? '';

    if (gut.isNotEmpty) {
      items.add(_SignalTile(
        color: StatColors.intuition,
        icon: LucideIcons.brain,
        title: S.tr(lang, 'perk_gut_title'),
        body: gut,
      ));
    }
    if (profiler.isNotEmpty) {
      items.add(_SignalTile(
        color: StatColors.intuition,
        icon: LucideIcons.userSearch,
        title: S.tr(lang, 'perk_profiler_title'),
        body: profiler,
      ));
    }
    if (sector.isNotEmpty) {
      items.add(_SignalTile(
        color: StatColors.awareness,
        icon: LucideIcons.scanEye,
        title: S.tr(lang, 'perk_sector_title'),
        body: '${S.tr(lang, 'perk_sector_body')}: ${S.tr(lang, 'zone_$sector')}',
      ));
    }
    final clueCount = (signals['clue_count'] as num?)?.toInt() ?? 0;
    if (clueCount > 0) {
      items.add(_SignalTile(
        color: StatColors.awareness,
        icon: LucideIcons.scanSearch,
        title: S.tr(lang, 'perk_focus_title'),
        body: S.tr(lang, 'perk_focus_body').replaceAll('{n}', '$clueCount'),
      ));
    }
    if (signals['pressure_proof_active'] == true) {
      items.add(_SignalTile(
        color: StatColors.speed,
        icon: LucideIcons.shieldHalf,
        title: S.tr(lang, 'perk_pressure_proof_title'),
        body: S.tr(lang, 'perk_pressure_proof_body'),
      ));
    }
    if (signals['authority_audit_banner'] == true) {
      items.add(_SignalTile(
        color: StatColors.resilience,
        icon: LucideIcons.badgeAlert,
        title: S.tr(lang, 'authority_flag'),
        body: S.tr(lang, 'perk_authority_body'),
      ));
    }
    if (signals['artificial_deadline_warning'] == true) {
      items.add(_SignalTile(
        color: StatColors.speed,
        icon: LucideIcons.timerOff,
        title: S.tr(lang, 'deadline_flag'),
        body: S.tr(lang, 'perk_deadline_body'),
      ));
    }
    if (signals['iron_mind_active'] == true) {
      items.add(_SignalTile(
        color: StatColors.resilience,
        icon: LucideIcons.shieldCheck,
        title: S.tr(lang, 'perk_iron_mind_title'),
        body: S.tr(lang, 'perk_iron_mind_body'),
      ));
    }
    if (items.isEmpty) return const SizedBox.shrink();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final w in items) Padding(padding: const EdgeInsets.only(bottom: 8), child: w),
      ],
    );
  }
}

class _SignalTile extends StatelessWidget {
  final Color color;
  final IconData icon;
  final String title;
  final String body;

  const _SignalTile({
    required this.color,
    required this.icon,
    required this.title,
    required this.body,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.10),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: color.withValues(alpha: 0.45)),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, size: 17, color: color),
          const SizedBox(width: 9),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: TextStyle(fontSize: 12, fontWeight: FontWeight.w800, color: color),
                ),
                const SizedBox(height: 2),
                Text(
                  body,
                  style: TextStyle(fontSize: 12.5, height: 1.35, color: pal.inkPrimary),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

/// Active perk buttons: Eagle Eye (Awareness 50) and Sixth Sense (Intuition 20).
class ActivePerkBar extends StatelessWidget {
  final String lang;
  final Map<String, dynamic> signals;
  final bool busy;
  final int freezeRemaining;
  final String? sixthSenseWord;
  final ValueChanged<String> onUsePerk;

  const ActivePerkBar({
    super.key,
    required this.lang,
    required this.signals,
    required this.busy,
    required this.freezeRemaining,
    required this.sixthSenseWord,
    required this.onUsePerk,
  });

  @override
  Widget build(BuildContext context) {
    final chips = <Widget>[];
    if (signals['eagle_eye_available'] == true || freezeRemaining > 0) {
      chips.add(_PerkChip(
        color: StatColors.awareness,
        icon: LucideIcons.eye,
        label: freezeRemaining > 0
            ? '${S.tr(lang, 'perk_eagle_active')} ${freezeRemaining}s'
            : S.tr(lang, 'eagle_eye'),
        active: freezeRemaining > 0,
        onTap: busy || freezeRemaining > 0 ? null : () => onUsePerk('eagle_eye'),
      ));
    }
    if (signals['sixth_sense_available'] == true || sixthSenseWord != null) {
      chips.add(_PerkChip(
        color: StatColors.intuition,
        icon: LucideIcons.sparkles,
        label: sixthSenseWord != null
            ? '${S.tr(lang, 'sixth_sense')}: $sixthSenseWord'
            : S.tr(lang, 'sixth_sense'),
        active: sixthSenseWord != null,
        onTap: busy || sixthSenseWord != null ? null : () => onUsePerk('sixth_sense'),
      ));
    }
    if (chips.isEmpty) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Wrap(spacing: 8, runSpacing: 8, children: chips),
    );
  }
}

class _PerkChip extends StatelessWidget {
  final Color color;
  final IconData icon;
  final String label;
  final bool active;
  final VoidCallback? onTap;

  const _PerkChip({
    required this.color,
    required this.icon,
    required this.label,
    required this.active,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return CactusPressable(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 11, vertical: 7),
        decoration: BoxDecoration(
          color: active ? color.withValues(alpha: 0.22) : color.withValues(alpha: 0.10),
          borderRadius: BorderRadius.circular(99),
          border: Border.all(color: color.withValues(alpha: active ? 0.9 : 0.5), width: 1.4),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 14, color: color),
            const SizedBox(width: 6),
            Text(
              label,
              style: TextStyle(fontSize: 12, fontWeight: FontWeight.w800, color: color),
            ),
          ],
        ),
      ),
    );
  }
}

/// Pressure countdown for phone / wire cases. Speed perks already stretch the limit on the
/// server (`effective_time_limit_seconds`); the bar freezes during Eagle Eye / breath pauses.
class PressureTimerBar extends StatelessWidget {
  final String lang;
  final int limitSeconds;
  final int pressureElapsed;
  final bool frozen;

  const PressureTimerBar({
    super.key,
    required this.lang,
    required this.limitSeconds,
    required this.pressureElapsed,
    required this.frozen,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final left = (limitSeconds - pressureElapsed).clamp(0, limitSeconds);
    final ratio = limitSeconds == 0 ? 0.0 : left / limitSeconds;
    final color = frozen
        ? StatColors.awareness
        : (ratio < 0.25 ? StatColors.resilience : StatColors.speed);
    final mm = (left ~/ 60).toString();
    final ss = (left % 60).toString().padLeft(2, '0');
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Row(
        children: [
          Icon(frozen ? LucideIcons.snowflake : LucideIcons.timer, size: 15, color: color),
          const SizedBox(width: 7),
          Expanded(
            child: ClipRRect(
              borderRadius: BorderRadius.circular(99),
              child: LinearProgressIndicator(
                value: ratio,
                minHeight: 7,
                color: color,
                backgroundColor: pal.surface2,
              ),
            ),
          ),
          const SizedBox(width: 8),
          Text(
            left == 0 ? S.tr(lang, 'pressure_time_up') : '$mm:$ss',
            style: TextStyle(fontSize: 12, fontWeight: FontWeight.w800, color: color),
          ),
        ],
      ),
    );
  }
}

/// Tactic chips for the verdict (and the early-prediction sheet). Options eliminated by
/// Intuition Lv.35 are shown struck-through and disabled.
class TacticPicker extends StatelessWidget {
  final String lang;
  final List<Map<String, dynamic>> options;
  final String? selected;
  final ValueChanged<String> onSelect;

  const TacticPicker({
    super.key,
    required this.lang,
    required this.options,
    required this.selected,
    required this.onSelect,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final opt in options)
          Builder(builder: (_) {
            final code = opt['code'].toString();
            final eliminated = opt['eliminated_by_intuition'] == true;
            final isSel = selected == code;
            return Padding(
              padding: const EdgeInsets.only(bottom: 6),
              child: CactusPressable(
                onTap: eliminated ? null : () => onSelect(code),
                child: AnimatedContainer(
                  duration: const Duration(milliseconds: 120),
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
                  decoration: BoxDecoration(
                    color: isSel ? CactusColors.danger.withValues(alpha: 0.12) : pal.surface2,
                    borderRadius: BorderRadius.circular(13),
                    border: Border.all(
                      color: isSel ? CactusColors.danger : pal.border,
                      width: isSel ? 1.8 : 1.2,
                    ),
                  ),
                  child: Row(
                    children: [
                      Icon(
                        eliminated
                            ? LucideIcons.ban
                            : (isSel ? LucideIcons.circleDot : LucideIcons.circle),
                        size: 15,
                        color: eliminated
                            ? pal.inkMuted
                            : (isSel ? CactusColors.danger : pal.inkSecondary),
                      ),
                      const SizedBox(width: 9),
                      Expanded(
                        child: Text(
                          opt['label'].toString(),
                          style: TextStyle(
                            fontSize: 12.5,
                            fontWeight: FontWeight.w700,
                            color: eliminated ? pal.inkMuted : pal.inkPrimary,
                            decoration: eliminated ? TextDecoration.lineThrough : null,
                          ),
                        ),
                      ),
                      if (eliminated)
                        Text(
                          S.tr(lang, 'eliminated_tag'),
                          style: const TextStyle(
                            fontSize: 10.5,
                            fontWeight: FontWeight.w800,
                            color: StatColors.intuition,
                          ),
                        ),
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

/// Post-session transparency card: exactly which actions grew which stat ().
class StatGrowthCard extends StatelessWidget {
  final String lang;
  final List<Map<String, dynamic>> contributions;

  const StatGrowthCard({super.key, required this.lang, required this.contributions});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CactusCard(
      padding: const EdgeInsets.all(15),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            S.tr(lang, 'stat_growth_title'),
            style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 14),
          ),
          const SizedBox(height: 8),
          if (contributions.isEmpty)
            Text(
              S.tr(lang, 'stat_growth_none'),
              style: TextStyle(fontSize: 12.5, color: pal.inkSecondary),
            ),
          for (final c in contributions)
            Builder(builder: (_) {
              final stat = c['stat'].toString();
              final color = StatColors.of(stat);
              final applied = (c['applied_delta'] as num?)?.toInt() ??
                  (c['delta'] as num?)?.toInt() ??
                  0;
              final newValue = (c['new_value'] as num?)?.toInt();
              return Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Container(
                      width: 30,
                      height: 30,
                      decoration: BoxDecoration(
                        color: color.withValues(alpha: 0.14),
                        shape: BoxShape.circle,
                      ),
                      child: Icon(StatColors.icon(stat), size: 15, color: color),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            '${S.tr(lang, 'stat_$stat')}  +$applied'
                            '${newValue != null ? '  →  $newValue/50' : ''}',
                            style: TextStyle(
                              fontSize: 13,
                              fontWeight: FontWeight.w800,
                              color: color,
                            ),
                          ),
                          Text(
                            c['reason'].toString(),
                            style: TextStyle(fontSize: 12.5, color: pal.inkSecondary, height: 1.3),
                          ),
                        ],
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

/// Resilience Lv.35 "Cognitive Reset": a 2-second non-dismissible pause.
Future<void> showTakeABreathPause(BuildContext context, String lang) async {
  final nav = Navigator.of(context, rootNavigator: true);
  showDialog<void>(
    context: context,
    barrierDismissible: false,
    barrierColor: Colors.black.withValues(alpha: 0.55),
    builder: (ctx) => PopScope(
      canPop: false,
      child: Center(
        child: Material(
          color: Colors.transparent,
          child: Container(
            margin: const EdgeInsets.symmetric(horizontal: 32),
            padding: const EdgeInsets.all(22),
            decoration: BoxDecoration(
              color: CactusPalette.of(ctx).surface1,
              borderRadius: BorderRadius.circular(22),
              border: Border.all(color: StatColors.resilience, width: 1.6),
            ),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(LucideIcons.wind, size: 40, color: StatColors.resilience),
                const SizedBox(height: 10),
                Text(
                  S.tr(lang, 'perk_breath_title'),
                  textAlign: TextAlign.center,
                  style: const TextStyle(
                    fontSize: 17,
                    fontWeight: FontWeight.w900,
                    color: StatColors.resilience,
                  ),
                ),
                const SizedBox(height: 6),
                Text(
                  S.tr(lang, 'breath_pause'),
                  textAlign: TextAlign.center,
                  style: const TextStyle(fontSize: 13.5, fontWeight: FontWeight.w600),
                ),
              ],
            ),
          ),
        ),
      ),
    ),
  );
  await Future<void>.delayed(const Duration(seconds: 2));
  if (nav.canPop()) nav.pop();
}
