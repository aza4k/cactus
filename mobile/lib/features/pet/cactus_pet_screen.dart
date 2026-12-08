import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_mascot.dart';
import '../../core/widgets/cactus_widgets.dart';
import '../../main.dart';
import 'pet_chat_screen.dart';

/// Level -> look unlocked at that level, shown as the mascot's mood.
const petOutfits = <(String, CactusMood, int)>[
  ('wave', CactusMood.wave, 0),
  ('detective', CactusMood.detective, 1),
  ('idea', CactusMood.idea, 2),
  ('shield', CactusMood.shield, 3),
  ('crown', CactusMood.crown, 4),
];

const _abilityIcons = <String, IconData>{
  'chat': LucideIcons.messageCircle,
  'check': LucideIcons.scanSearch,
  'image': LucideIcons.image,
  'coach': LucideIcons.graduationCap,
  'voice': LucideIcons.volume2,
};

CactusMood petMoodFor(String outfit) => petOutfits
    .firstWhere((o) => o.$1 == outfit, orElse: () => petOutfits.first)
    .$2;

/// The Cactus pet: grows smarter with the player's Reputation (AI levels 0..4).
class CactusPetScreen extends ConsumerStatefulWidget {
  const CactusPetScreen({super.key});

  @override
  ConsumerState<CactusPetScreen> createState() => _CactusPetScreenState();
}

class _CactusPetScreenState extends ConsumerState<CactusPetScreen> {
  Map<String, dynamic>? _state;
  bool _loading = true;
  CactusMood? _reaction;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _load());
  }

  Future<void> _load() async {
    try {
      final data = await ref
          .read(companionRepositoryProvider)
          .fetchState(ref.read(localeProvider));
      if (!mounted) return;
      setState(() {
        _state = data;
        _loading = false;
      });
      final e = (data['energy'] as num?)?.toInt();
      final m = (data['energy_max'] as num?)?.toInt();
      if (e != null && m != null) {
        ref.read(cactusCompanionProvider.notifier).syncPetEnergy(e, m);
      }
      // A look from a level the player no longer has (or never had) falls back to the default.
      final level = (data['level'] as num?)?.toInt() ?? 0;
      final eq = ref.read(cactusCompanionProvider).equippedOutfit;
      final need = petOutfits
          .firstWhere((o) => o.$1 == eq, orElse: () => petOutfits.first)
          .$3;
      if (need > level) {
        ref.read(cactusCompanionProvider.notifier).equipOutfit('wave');
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _pet() {
    // Petting is just for fun: energy comes from solved cases, not from taps.
    setState(() => _reaction = CactusMood.love);
    Future<void>.delayed(const Duration(milliseconds: 1300), () {
      if (mounted) setState(() => _reaction = null);
    });
  }

  Future<void> _openChat() async {
    await Navigator.of(
      context,
    ).push(MaterialPageRoute<void>(builder: (_) => const PetChatScreen()));
    if (mounted) _load();
  }

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);
    final pal = CactusPalette.of(context);
    final companion = ref.watch(cactusCompanionProvider);
    ref.listen<int>(shellTabProvider, (prev, next) {
      if (next == 2 && prev != 2) _load();
    });
    ref.listen<num?>(
      authProvider.select((a) => a.stats['reputation'] as num?),
      (prev, next) {
        if (prev != next) _load();
      },
    );

    final st = _state ?? const <String, dynamic>{};
    final level = (st['level'] as num?)?.toInt() ?? 0;
    final rep =
        (st['reputation'] as num?)?.toInt() ??
        (ref.watch(authProvider).stats['reputation'] as num?)?.toInt() ??
        0;
    final nextRep = (st['next_level_rep'] as num?)?.toInt();
    final levels = ((st['levels'] as List?) ?? const [])
        .whereType<Map>()
        .map((e) => Map<String, dynamic>.from(e))
        .toList();
    final energy = (st['energy'] as num?)?.toInt() ?? 0;
    final energyMax = (st['energy_max'] as num?)?.toInt() ?? 0;
    final chatCost =
        ((st['energy_costs'] as Map?)?['chat'] as num?)?.toInt() ?? 0;
    final caseRecharge = (st['case_recharge'] as num?)?.toInt() ?? 15;
    final tired = level > 0 && _state != null && energy < chatCost;
    final mood = level == 0
        ? CactusMood.sleeping
        : (_reaction ??
              (tired ? CactusMood.sleeping : petMoodFor(companion.equippedOutfit)));

    return RefreshIndicator(
      color: CactusColors.lime,
      onRefresh: _load,
      child: ListView(
        physics: const AlwaysScrollableScrollPhysics(),
        padding: const EdgeInsets.fromLTRB(20, 14, 20, 28),
        children: [
          Row(
            children: [
              Text(
                S.tr(lang, 'nav_pet'),
                style: const TextStyle(
                  fontSize: 22,
                  fontWeight: FontWeight.w700,
                ),
              ),
              if (level > 0)
                Tooltip(
                  triggerMode: TooltipTriggerMode.tap,
                  showDuration: const Duration(seconds: 6),
                  margin: const EdgeInsets.symmetric(horizontal: 24),
                  padding: const EdgeInsets.all(12),
                  textStyle: TextStyle(fontSize: 13, height: 1.35, color: pal.inkPrimary),
                  decoration: BoxDecoration(
                    color: pal.surface2,
                    borderRadius: BorderRadius.circular(14),
                    border: Border.all(color: pal.border),
                  ),
                  message: [
                    S.tr(lang, 'pet_energy_explain')
                        .replaceAll('{cost}', '$chatCost')
                        .replaceAll('{gain}', '$caseRecharge'),
                    if (nextRep != null)
                      S.tr(lang, 'pet_next_level')
                          .replaceAll('{lvl}', '${level + 1}')
                          .replaceAll('{n}', '${(nextRep - rep).clamp(0, 100)}'),
                  ].join('\n'),
                  child: Padding(
                    padding: const EdgeInsets.all(8),
                    child: Icon(LucideIcons.circleHelp, size: 20, color: pal.inkMuted),
                  ),
                ),
              const Spacer(),
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 6,
                ),
                decoration: BoxDecoration(
                  color: pal.surface2,
                  borderRadius: BorderRadius.circular(999),
                ),
                child: Text(
                  '${S.tr(lang, 'pet_lvl_short')} $level · ${S.tr(lang, 'pet_lvl_$level')}',
                  style: TextStyle(
                    fontSize: 13,
                    fontWeight: FontWeight.w600,
                    color: pal.accentInk,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),

          // Hero: the pet, its line and energy
          Container(
            padding: const EdgeInsets.fromLTRB(18, 18, 18, 20),
            decoration: BoxDecoration(
              color: pal.surface1,
              borderRadius: BorderRadius.circular(26),
            ),
            child: Column(
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 14,
                    vertical: 10,
                  ),
                  decoration: BoxDecoration(
                    color: pal.surface2,
                    borderRadius: BorderRadius.circular(18),
                  ),
                  child: Text(
                    S.tr(lang, 'pet_bubble_$level'),
                    textAlign: TextAlign.center,
                    style: const TextStyle(fontSize: 14.5, height: 1.35),
                  ),
                ),
                const SizedBox(height: 8),
                CactusMascot(mood: mood, size: 150, onTap: _pet),
                const SizedBox(height: 10),
                Row(
                  children: [
                    Icon(
                      LucideIcons.zap,
                      size: 16,
                      color: tired ? CactusColors.danger : CactusColors.lime,
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: ClipRRect(
                        borderRadius: BorderRadius.circular(99),
                        child: LinearProgressIndicator(
                          value: energyMax > 0
                              ? (energy / energyMax).clamp(0.0, 1.0)
                              : 0,
                          minHeight: 7,
                          backgroundColor: pal.surface2,
                          color: tired
                              ? CactusColors.danger
                              : CactusColors.lime,
                        ),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Text(
                      level == 0 ? '—' : '$energy/$energyMax',
                      style: TextStyle(fontSize: 12.5, color: pal.inkSecondary),
                    ),
                  ],
                ),
              ],
            ),
          ),
          if (tired) ...[
            const SizedBox(height: 8),
            Text(
              S.tr(lang, 'pet_energy_tired').replaceAll('{gain}', '$caseRecharge'),
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 12.5, color: CactusColors.danger),
            ),
          ],
          const SizedBox(height: 14),

          if (_loading && _state == null)
            const Padding(
              padding: EdgeInsets.all(20),
              child: Center(
                child: CircularProgressIndicator(color: CactusColors.lime),
              ),
            )
          else if (level == 0)
            _LockedCard(lang: lang, rep: rep, need: nextRep ?? 21)
          else ...[
            SizedBox(
              height: 54,
              child: FilledButton.icon(
                onPressed: _openChat,
                icon: const Icon(LucideIcons.messageCircle, size: 20),
                label: Text(S.tr(lang, 'pet_talk')),
                style: FilledButton.styleFrom(
                  backgroundColor: CactusColors.lime,
                  foregroundColor: const Color(0xFF10171A),
                  shape: const StadiumBorder(),
                  textStyle: const TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ),
            ),
          ],

          const SizedBox(height: 26),
          CactusSectionHeader(title: S.tr(lang, 'pet_levels_title')),
          const SizedBox(height: 12),
          for (var i = 1; i < levels.length; i++)
            _LevelRow(
              data: {...levels[i], '_prev': levels[i - 1]['abilities']},
              current: level,
              rep: rep,
              lang: lang,
            ),

          const SizedBox(height: 18),
          CactusSectionHeader(title: S.tr(lang, 'pet_outfits')),
          const SizedBox(height: 12),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              for (final o in petOutfits)
                _OutfitTile(
                  mood: o.$2,
                  unlockLevel: o.$3,
                  locked: o.$3 > level,
                  selected: companion.equippedOutfit == o.$1 && o.$3 <= level,
                  lang: lang,
                  onTap: () => ref
                      .read(cactusCompanionProvider.notifier)
                      .equipOutfit(o.$1),
                ),
            ],
          ),
        ],
      ),
    );
  }
}

class _LockedCard extends StatelessWidget {
  final String lang;
  final int rep;
  final int need;

  const _LockedCard({
    required this.lang,
    required this.rep,
    required this.need,
  });

  @override
  Widget build(BuildContext context) {
    const ink = Color(0xFF10171A);
    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: CactusColors.lime,
        borderRadius: BorderRadius.circular(24),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Icon(LucideIcons.lock, size: 18, color: ink),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  S.tr(lang, 'pet_locked_title'),
                  style: const TextStyle(
                    fontSize: 17,
                    fontWeight: FontWeight.w800,
                    color: ink,
                  ),
                ),
              ),
              Text(
                '$rep / $need',
                style: const TextStyle(fontWeight: FontWeight.w700, color: ink),
              ),
            ],
          ),
          const SizedBox(height: 6),
          Text(
            S.tr(lang, 'pet_locked_body').replaceAll('{n}', '$need'),
            style: TextStyle(
              fontSize: 13.5,
              color: ink.withValues(alpha: 0.75),
            ),
          ),
          const SizedBox(height: 12),
          ClipRRect(
            borderRadius: BorderRadius.circular(99),
            child: LinearProgressIndicator(
              value: (rep / need).clamp(0.0, 1.0),
              minHeight: 8,
              backgroundColor: ink.withValues(alpha: 0.15),
              color: ink,
            ),
          ),
        ],
      ),
    );
  }
}

class _LevelRow extends StatelessWidget {
  final Map<String, dynamic> data;
  final int current;
  final int rep;
  final String lang;

  const _LevelRow({
    required this.data,
    required this.current,
    required this.rep,
    required this.lang,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final lvl = (data['level'] as num?)?.toInt() ?? 0;
    final minRep = (data['min_rep'] as num?)?.toInt() ?? 0;
    final abilities = ((data['abilities'] as List?) ?? const [])
        .map((e) => e.toString())
        .toList();
    final reached = lvl <= current;
    final isCurrent = lvl == current;
    // Show only what this level adds on top of the previous one.
    final prevAbilities = <String>{
      for (final a in ((data['_prev'] as List?) ?? const [])) a.toString(),
    };
    final added = abilities.where((a) => !prevAbilities.contains(a)).toList();

    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Opacity(
        opacity: reached ? 1 : 0.6,
        child: Container(
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(
            color: isCurrent ? CactusColors.limeCardTint : pal.surface1,
            borderRadius: BorderRadius.circular(22),
            border: isCurrent
                ? Border.all(
                    color: CactusColors.lime.withValues(alpha: 0.6),
                    width: 1.4,
                  )
                : null,
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    width: 36,
                    height: 36,
                    alignment: Alignment.center,
                    decoration: BoxDecoration(
                      color: reached ? CactusColors.lime : pal.surface2,
                      shape: BoxShape.circle,
                    ),
                    child: reached
                        ? Text(
                            '$lvl',
                            style: const TextStyle(
                              fontWeight: FontWeight.w800,
                              color: Color(0xFF10171A),
                            ),
                          )
                        : Icon(LucideIcons.lock, size: 15, color: pal.inkMuted),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          S.tr(lang, 'pet_lvl_$lvl'),
                          style: const TextStyle(
                            fontSize: 15.5,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                        Text(
                          S.tr(lang, 'pet_rep_needed').replaceAll('{n}', '$minRep'),
                          style: TextStyle(
                            fontSize: 12.5,
                            color: pal.inkSecondary,
                          ),
                        ),
                      ],
                    ),
                  ),
                  Text(
                    '${data['daily_limit']}',
                    style: TextStyle(
                      fontSize: 17,
                      fontWeight: FontWeight.w800,
                      color: pal.accentInk,
                    ),
                  ),
                  const SizedBox(width: 4),
                  SizedBox(
                    width: 58,
                    child: Text(
                      S.tr(lang, 'pet_per_day'),
                      style: TextStyle(
                        fontSize: 10.5,
                        height: 1.15,
                        color: pal.inkMuted,
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 10),
              Wrap(
                spacing: 6,
                runSpacing: 6,
                children: [
                  for (final a in added)
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 10,
                        vertical: 6,
                      ),
                      decoration: BoxDecoration(
                        color: pal.surface2,
                        borderRadius: BorderRadius.circular(999),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(
                            _abilityIcons[a] ?? LucideIcons.sparkles,
                            size: 14,
                            color: pal.accentInk,
                          ),
                          const SizedBox(width: 6),
                          Text(
                            S.tr(lang, 'pet_ability_$a'),
                            style: const TextStyle(fontSize: 12.5),
                          ),
                        ],
                      ),
                    ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _OutfitTile extends StatelessWidget {
  final CactusMood mood;
  final int unlockLevel;
  final bool locked;
  final bool selected;
  final String lang;
  final VoidCallback onTap;

  const _OutfitTile({
    required this.mood,
    required this.unlockLevel,
    required this.locked,
    required this.selected,
    required this.lang,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return CactusPressable(
      onTap: locked ? null : onTap,
      child: Column(
        children: [
          Container(
            width: 58,
            height: 58,
            decoration: BoxDecoration(
              color: pal.surface1,
              shape: BoxShape.circle,
              border: Border.all(
                color: selected ? CactusColors.lime : Colors.transparent,
                width: 2.5,
              ),
            ),
            child: Stack(
              alignment: Alignment.center,
              children: [
                Opacity(
                  opacity: locked ? 0.35 : 1,
                  child: CactusMascot(
                    mood: mood,
                    size: 46,
                    interactiveBounce: false,
                  ),
                ),
                if (locked)
                  Icon(LucideIcons.lock, size: 16, color: pal.inkSecondary),
              ],
            ),
          ),
          const SizedBox(height: 6),
          Text(
            '${S.tr(lang, 'pet_lvl_short')} $unlockLevel',
            style: TextStyle(
              fontSize: 11.5,
              color: locked ? pal.inkMuted : pal.inkSecondary,
            ),
          ),
        ],
      ),
    );
  }
}
