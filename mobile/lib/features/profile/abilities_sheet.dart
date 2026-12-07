import 'package:flutter/material.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';

import '../../core/l10n/strings.dart';
import '../../core/theme/cactus_theme.dart';

/// Skills & abilities: for each of the four skills, its value, how to grow it and the
/// abilities it unlocks (with the level each needs); then the synergies with what is missing.
const _statOrder = ['awareness', 'intuition', 'speed', 'resilience'];

const _statIcons = {
  'awareness': LucideIcons.eye,
  'intuition': LucideIcons.brain,
  'speed': LucideIcons.zap,
  'resilience': LucideIcons.shieldCheck,
};

Color statColor(String stat) => switch (stat) {
  'awareness' => CactusColors.statAwareness,
  'intuition' => CactusColors.statIntuition,
  'speed' => CactusColors.statSpeed,
  _ => CactusColors.statResilience,
};

Future<void> showAbilitiesSheet(
  BuildContext context, {
  required String lang,
  required Map<String, int> stats,
  required Map<String, List<Map<String, dynamic>>> tree,
  required List<Map<String, dynamic>> synergies,
  String? focusStat,
}) {
  return showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    backgroundColor: Colors.transparent,
    builder: (ctx) {
      final pal = CactusPalette.of(ctx);
      final order = [
        if (focusStat != null && _statOrder.contains(focusStat)) focusStat,
        ..._statOrder.where((s) => s != focusStat),
      ];
      return DraggableScrollableSheet(
        initialChildSize: 0.86,
        maxChildSize: 0.95,
        minChildSize: 0.5,
        expand: false,
        builder: (_, scroll) => Container(
          decoration: BoxDecoration(
            color: pal.surface1,
            borderRadius: const BorderRadius.vertical(top: Radius.circular(28)),
          ),
          child: ListView(
            controller: scroll,
            padding: const EdgeInsets.fromLTRB(18, 12, 18, 28),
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
                S.tr(lang, 'abil_title'),
                style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800),
              ),
              const SizedBox(height: 6),
              Text(
                S.tr(lang, 'abil_intro'),
                style: TextStyle(fontSize: 13.5, height: 1.4, color: pal.inkSecondary),
              ),
              const SizedBox(height: 16),
              for (final stat in order) ...[
                _StatSection(
                  lang: lang,
                  stat: stat,
                  value: stats[stat] ?? 0,
                  perks: tree[stat] ?? const [],
                ),
                const SizedBox(height: 14),
              ],
              if (synergies.isNotEmpty) ...[
                const SizedBox(height: 6),
                Text(
                  S.tr(lang, 'synergies'),
                  style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 4),
                Text(
                  S.tr(lang, 'abil_syn_intro'),
                  style: TextStyle(fontSize: 13, height: 1.4, color: pal.inkSecondary),
                ),
                const SizedBox(height: 10),
                for (final syn in synergies)
                  _SynergyCard(lang: lang, syn: syn, stats: stats),
              ],
            ],
          ),
        ),
      );
    },
  );
}

class _StatSection extends StatelessWidget {
  final String lang;
  final String stat;
  final int value;
  final List<Map<String, dynamic>> perks;

  const _StatSection({
    required this.lang,
    required this.stat,
    required this.value,
    required this.perks,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final color = statColor(stat);
    final sorted = [...perks]
      ..sort(
        (a, b) => ((a['level_required'] as num?) ?? 0).compareTo(
          (b['level_required'] as num?) ?? 0,
        ),
      );
    return Container(
      padding: const EdgeInsets.fromLTRB(14, 14, 14, 8),
      decoration: BoxDecoration(
        color: pal.surface2,
        borderRadius: BorderRadius.circular(22),
        border: Border.all(color: color.withValues(alpha: 0.35)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                width: 38,
                height: 38,
                decoration: BoxDecoration(
                  color: color.withValues(alpha: 0.16),
                  shape: BoxShape.circle,
                ),
                child: Icon(_statIcons[stat], size: 19, color: color),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  S.tr(lang, 'stat_$stat'),
                  style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w800),
                ),
              ),
              Text.rich(
                TextSpan(
                  children: [
                    TextSpan(
                      text: '$value',
                      style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.w800,
                        color: color,
                      ),
                    ),
                    TextSpan(
                      text: ' / 50',
                      style: TextStyle(fontSize: 12.5, color: pal.inkMuted),
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          ClipRRect(
            borderRadius: BorderRadius.circular(99),
            child: LinearProgressIndicator(
              value: (value / 50).clamp(0.0, 1.0),
              minHeight: 7,
              backgroundColor: pal.surface1,
              color: color,
            ),
          ),
          const SizedBox(height: 10),
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(LucideIcons.trendingUp, size: 15, color: pal.inkSecondary),
              const SizedBox(width: 6),
              Expanded(
                child: Text(
                  S.tr(lang, 'abil_how_$stat'),
                  style: TextStyle(fontSize: 12.5, height: 1.4, color: pal.inkSecondary),
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          for (final p in sorted) _PerkRow(lang: lang, perk: p, value: value, color: color),
        ],
      ),
    );
  }
}

class _PerkRow extends StatelessWidget {
  final String lang;
  final Map<String, dynamic> perk;
  final int value;
  final Color color;

  const _PerkRow({
    required this.lang,
    required this.perk,
    required this.value,
    required this.color,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final need = (perk['level_required'] as num?)?.toInt() ?? 0;
    final unlocked = perk['unlocked'] == true || value >= need;
    final left = (need - value).clamp(0, 50);
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Container(
        padding: const EdgeInsets.fromLTRB(12, 11, 12, 11),
        decoration: BoxDecoration(
          color: unlocked ? color.withValues(alpha: 0.12) : pal.surface1,
          borderRadius: BorderRadius.circular(16),
        ),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(
              unlocked ? LucideIcons.circleCheck : LucideIcons.lock,
              size: 18,
              color: unlocked ? color : pal.inkMuted,
            ),
            const SizedBox(width: 10),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    (perk['name'] ?? '').toString(),
                    style: TextStyle(
                      fontSize: 14.5,
                      fontWeight: FontWeight.w700,
                      color: unlocked ? null : pal.inkSecondary,
                    ),
                  ),
                  const SizedBox(height: 2),
                  Text(
                    (perk['description'] ?? '').toString(),
                    style: TextStyle(fontSize: 12.5, height: 1.35, color: pal.inkSecondary),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    unlocked
                        ? S.tr(lang, 'abil_active')
                        : S
                              .tr(lang, 'abil_points_left')
                              .replaceAll('{n}', '$left')
                              .replaceAll('{lvl}', '$need'),
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w700,
                      color: unlocked ? color : pal.inkMuted,
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(width: 8),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
              decoration: BoxDecoration(
                color: unlocked ? color.withValues(alpha: 0.2) : pal.surface2,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                '${S.tr(lang, 'abil_lvl')} $need',
                style: TextStyle(
                  fontSize: 11.5,
                  fontWeight: FontWeight.w800,
                  color: unlocked ? color : pal.inkMuted,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _SynergyCard extends StatelessWidget {
  final String lang;
  final Map<String, dynamic> syn;
  final Map<String, int> stats;

  const _SynergyCard({required this.lang, required this.syn, required this.stats});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final reqs = Map<String, dynamic>.from((syn['requirements'] as Map?) ?? const {});
    final unlocked =
        syn['unlocked'] == true ||
        (reqs.isNotEmpty &&
            reqs.entries.every((e) => (stats[e.key] ?? 0) >= ((e.value as num?) ?? 0)));
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: unlocked ? pal.accentTint : pal.surface2,
          borderRadius: BorderRadius.circular(18),
          border: Border.all(
            color: unlocked ? pal.accentInk.withValues(alpha: 0.45) : pal.border,
          ),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(
                  unlocked ? LucideIcons.sparkles : LucideIcons.lock,
                  size: 17,
                  color: unlocked ? pal.accentInk : pal.inkMuted,
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    (syn['name'] ?? '').toString(),
                    style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 15),
                  ),
                ),
                if (unlocked)
                  Text(
                    S.tr(lang, 'abil_active'),
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w700,
                      color: pal.accentInk,
                    ),
                  ),
              ],
            ),
            const SizedBox(height: 4),
            Text(
              (syn['description'] ?? '').toString(),
              style: TextStyle(fontSize: 12.5, height: 1.35, color: pal.inkSecondary),
            ),
            if (reqs.isNotEmpty) ...[
              const SizedBox(height: 10),
              Wrap(
                spacing: 6,
                runSpacing: 6,
                children: [
                  for (final e in reqs.entries)
                    _ReqChip(
                      label: S.tr(lang, 'stat_${e.key}'),
                      have: stats[e.key] ?? 0,
                      need: (e.value as num?)?.toInt() ?? 0,
                      color: statColor(e.key),
                    ),
                ],
              ),
            ],
          ],
        ),
      ),
    );
  }
}

class _ReqChip extends StatelessWidget {
  final String label;
  final int have;
  final int need;
  final Color color;

  const _ReqChip({
    required this.label,
    required this.have,
    required this.need,
    required this.color,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final done = have >= need;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
      decoration: BoxDecoration(
        color: done ? color.withValues(alpha: 0.18) : pal.surface1,
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: color.withValues(alpha: done ? 0.6 : 0.3)),
      ),
      child: Text(
        '$label ${have.clamp(0, need)}/$need',
        style: TextStyle(
          fontSize: 12,
          fontWeight: FontWeight.w700,
          color: done ? color : pal.inkSecondary,
        ),
      ),
    );
  }
}
