import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:intl/intl.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_widgets.dart';
import '../../core/widgets/reputation_badge.dart';
import '../../core/widgets/user_avatar.dart';
import '../../main.dart';

class RankingsScreen extends ConsumerStatefulWidget {
  const RankingsScreen({super.key});

  @override
  ConsumerState<RankingsScreen> createState() => _RankingsScreenState();
}

class _RankingsScreenState extends ConsumerState<RankingsScreen> {
  Map<String, dynamic>? _data;
  bool _loading = true;
  bool _loadError = false;
  String? _loadedLang;
  String _board = 'all_time'; // weekly | monthly | all_time | hall_of_fame

  // Reputation tier boundaries ().
  static const _tierFloors = [0, 21, 41, 71, 91, 100];

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final lang = ref.read(localeProvider);
    if (_loadedLang != lang) {
      _loadedLang = lang;
      _load(lang);
    }
  }

  Future<void> _load(String lang) async {
    final repo = ref.read(rankingsRepositoryProvider);
    var fresh = false;
    setState(() {
      _loading = _data == null;
      _loadError = false;
    });
    if (_data == null) {
      repo.fetchLeaderboards(lang, cachedOnly: true).then((cached) {
        if (!mounted || fresh) return;
        setState(() {
          _data = cached;
          _loading = false;
        });
      }).catchError((_) {});
    }
    try {
      final data = await repo.fetchLeaderboards(lang);
      fresh = true;
      if (mounted) {
        setState(() {
          _data = data;
          _loading = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() {
          _loading = false;
          _loadError = _data == null;
        });
      }
    }
  }

  List<Map<String, dynamic>> _rows() {
    final raw = (_data?[_board] as List?) ?? const [];
    return raw
        .whereType<Map>()
        .map((e) => Map<String, dynamic>.from(e))
        .take(_board == 'hall_of_fame' ? 100 : 30)
        .toList();
  }

  List<Map<String, dynamic>> _contenders() =>
      ((_data?['hall_of_fame_contenders'] as List?) ?? const [])
          .whereType<Map>()
          .map((e) => Map<String, dynamic>.from(e))
          .toList();

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);
    ref.listen<String>(localeProvider, (_, next) => _load(next));
    // The board is kept alive in the IndexedStack: reload it when the player's own Reputation
    // changes or the tab is opened, so the header and the player's own row always agree.
    ref.listen<num?>(
      authProvider.select((a) => a.stats['reputation'] as num?),
      (prev, next) {
        if (prev != next) _load(lang);
      },
    );
    ref.listen<int>(shellTabProvider, (prev, next) {
      if (next == 1 && prev != 1) _load(lang);
    });

    final pal = CactusPalette.of(context);
    final stats = ref.watch(authProvider).stats;
    final rep = (stats['reputation'] as num?)?.toInt() ?? 12;
    final hof = stats['hall_of_fame_unlocked'] == true;
    final rows = _rows();

    return RefreshIndicator(
      color: CactusColors.lime,
      onRefresh: () => _load(lang),
      child: ListView(
        physics: const AlwaysScrollableScrollPhysics(),
        padding: const EdgeInsets.fromLTRB(20, 14, 20, 28),
        children: [
          Text(
            S.tr(lang, 'nav_leagues'),
            style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: 16),
          _StandingCard(lang: lang, rep: rep, hof: hof, floors: _tierFloors),
          const SizedBox(height: 22),
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            child: Row(
              children: [
                for (final b in const ['all_time', 'monthly', 'weekly', 'hall_of_fame'])
                  Padding(
                    padding: const EdgeInsets.only(right: 8),
                    child: CactusPillChip(
                      label: S.tr(lang, 'board_$b'),
                      selected: _board == b,
                      onTap: () => setState(() => _board = b),
                    ),
                  ),
              ],
            ),
          ),
          const SizedBox(height: 16),
          if (_loading && _data == null)
            const Padding(
              padding: EdgeInsets.only(top: 40),
              child: Center(child: CircularProgressIndicator(color: CactusColors.lime)),
            )
          else if (_loadError && _data == null)
            Padding(
              padding: const EdgeInsets.only(top: 30),
              child: Column(
                children: [
                  Text(
                    S.tr(lang, 'err_network_clean'),
                    textAlign: TextAlign.center,
                    style: TextStyle(color: pal.inkSecondary),
                  ),
                  const SizedBox(height: 14),
                  CactusButton(
                    label: S.tr(lang, 'retry'),
                    icon: LucideIcons.refreshCw,
                    compact: true,
                    onPressed: () => _load(lang),
                  ),
                ],
              ),
            )
          else if (_board == 'hall_of_fame') ...[
            _HallInfoCard(lang: lang),
            const SizedBox(height: 14),
            if (rows.isEmpty)
              Padding(
                padding: const EdgeInsets.only(bottom: 10),
                child: Text(
                  S.tr(lang, 'hof_empty'),
                  style: TextStyle(color: pal.inkSecondary, height: 1.4),
                ),
              )
            else
              for (var i = 0; i < rows.length; i++)
                _RankRow(row: rows[i], index: i, board: _board, lang: lang),
            if (_contenders().isNotEmpty) ...[
              const SizedBox(height: 14),
              Text(
                S.tr(lang, 'hof_contenders'),
                style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 10),
              for (final (i, r) in _contenders().indexed)
                _RankRow(row: r, index: i, board: 'contenders', lang: lang),
            ],
          ]
          else if (rows.isEmpty)
            Padding(
              padding: const EdgeInsets.only(top: 30),
              child: Text(
                S.tr(lang, 'board_empty'),
                textAlign: TextAlign.center,
                style: TextStyle(color: pal.inkSecondary, height: 1.4),
              ),
            )
          else
            for (var i = 0; i < rows.length; i++)
              _RankRow(row: rows[i], index: i, board: _board, lang: lang),
        ],
      ),
    );
  }
}

/// Lime hero card: current tier, reputation and distance to the next tier.
class _StandingCard extends StatelessWidget {
  final String lang;
  final int rep;
  final bool hof;
  final List<int> floors;

  const _StandingCard({
    required this.lang,
    required this.rep,
    required this.hof,
    required this.floors,
  });

  @override
  Widget build(BuildContext context) {
    const ink = Color(0xFF10171A);
    final title = S.reputationTierTitle(lang, rep, hof: hof);

    var idx = 0;
    for (var i = 0; i < floors.length - 1; i++) {
      if (rep >= floors[i]) idx = i;
    }
    final maxed = hof || rep >= 91;
    final lo = floors[idx];
    final hi = floors[idx + 1];
    final progress = maxed ? 1.0 : ((rep - lo) / (hi - lo)).clamp(0.0, 1.0);
    final nextTitle = maxed ? '' : S.reputationTierTitle(lang, hi);

    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: CactusColors.lime,
        borderRadius: BorderRadius.circular(26),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  title,
                  style: const TextStyle(
                    fontSize: 22,
                    fontWeight: FontWeight.w800,
                    letterSpacing: -0.3,
                    color: ink,
                  ),
                ),
              ),
              Container(
                width: 46,
                height: 46,
                alignment: Alignment.center,
                decoration: const BoxDecoration(color: ink, shape: BoxShape.circle),
                child: ReputationBadge(reputation: rep, hallOfFame: hof, size: 30),
              ),
            ],
          ),
          const SizedBox(height: 2),
          Text.rich(
            TextSpan(
              children: [
                TextSpan(
                  text: '$rep',
                  style: const TextStyle(fontSize: 34, fontWeight: FontWeight.w800),
                ),
                TextSpan(
                  text: ' / 100 ${S.tr(lang, 'rep_short')}',
                  style: TextStyle(fontSize: 14, color: ink.withValues(alpha: 0.7)),
                ),
              ],
            ),
            style: const TextStyle(color: ink),
          ),
          const SizedBox(height: 14),
          ClipRRect(
            borderRadius: BorderRadius.circular(99),
            child: LinearProgressIndicator(
              value: progress,
              minHeight: 8,
              backgroundColor: ink.withValues(alpha: 0.15),
              color: ink,
            ),
          ),
          if (!maxed) ...[
            const SizedBox(height: 8),
            Text(
              '$nextTitle · ${hi - rep} ${S.tr(lang, 'rank_points_left')}',
              style: TextStyle(fontSize: 12.5, color: ink.withValues(alpha: 0.75)),
            ),
          ],
        ],
      ),
    );
  }
}

class _RankRow extends StatelessWidget {
  final Map<String, dynamic> row;
  final int index;
  final String board;
  final String lang;

  const _RankRow({
    required this.row,
    required this.index,
    required this.board,
    required this.lang,
  });

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    final r = row;
    final rank = (r['rank'] as num?)?.toInt() ?? index + 1;
    final isMe = r['is_me'] == true;
    final uname = r['username'].toString();
    final rep = (r['reputation'] as num?)?.toInt() ?? 0;
    final masterAura = r['has_master_aura'] == true;
    // Same wording as the standing card above, so the two never disagree.
    final tierTitle = S.reputationTierTitle(lang, rep, hof: board == 'hall_of_fame');

    String trailing = '$rep';
    if (board == 'contenders') {
      trailing = '−${(r['rep_to_go'] as num?)?.toInt() ?? (100 - rep)}';
    }
    if (board == 'hall_of_fame') {
      final at = DateTime.tryParse((r['inducted_at'] ?? '').toString());
      if (at != null) trailing = DateFormat('dd.MM.yyyy').format(at.toLocal());
    }
    final top3 = rank <= 3;

    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Container(
        padding: const EdgeInsets.fromLTRB(12, 12, 16, 12),
        decoration: BoxDecoration(
          color: isMe ? CactusColors.limeCardTint : pal.surface1,
          borderRadius: BorderRadius.circular(22),
          border: isMe ? Border.all(color: CactusColors.lime.withValues(alpha: 0.6), width: 1.4) : null,
        ),
        child: Row(
          children: [
            Container(
              width: 32,
              height: 32,
              alignment: Alignment.center,
              decoration: BoxDecoration(
                color: top3 ? CactusColors.lime : pal.surface2,
                shape: BoxShape.circle,
              ),
              child: Text(
                '$rank',
                style: TextStyle(
                  fontSize: 13,
                  fontWeight: FontWeight.w700,
                  color: top3 ? const Color(0xFF10171A) : pal.inkSecondary,
                ),
              ),
            ),
            const SizedBox(width: 12),
            Stack(
              clipBehavior: Clip.none,
              children: [
                UserAvatar(
                  seed: (r['avatar_seed'] ?? uname).toString(),
                  size: 44,
                  borderColor: masterAura ? ReputationBadge.gold : null,
                ),
                Positioned(
                  right: -3,
                  bottom: -3,
                  child: ReputationBadge(
                    reputation: rep,
                    hallOfFame: r['hall_of_fame'] == true || board == 'hall_of_fame',
                    size: 18,
                  ),
                ),
              ],
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    isMe ? '$uname (${S.tr(lang, 'you_tag')})' : uname,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600),
                  ),
                  if (tierTitle.isNotEmpty)
                    Text(
                      tierTitle,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(fontSize: 12.5, color: pal.inkSecondary),
                    ),
                ],
              ),
            ),
            const SizedBox(width: 8),
            Column(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Text(
                  trailing,
                  style: TextStyle(
                    fontSize: board == 'hall_of_fame' ? 13 : 18,
                    fontWeight: FontWeight.w800,
                    color: pal.accentInk,
                  ),
                ),
                if (board == 'contenders')
                  Text(S.tr(lang, 'hof_to_go'), style: TextStyle(fontSize: 11, color: pal.inkMuted))
                else if (board != 'hall_of_fame')
                  Text(S.tr(lang, 'rep_short'), style: TextStyle(fontSize: 11, color: pal.inkMuted)),
              ],
            ),
          ],
        ),
      ),
    );
  }
}


/// What the Hall of Fame is and how to get in (GDD Layer 3: Reputation 100 or all skills 50/50).
class _HallInfoCard extends StatelessWidget {
  final String lang;
  const _HallInfoCard({required this.lang});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: pal.surface1,
        borderRadius: BorderRadius.circular(22),
        border: Border.all(color: ReputationBadge.gold.withValues(alpha: 0.45)),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const ReputationBadge(reputation: 100, hallOfFame: true, size: 38),
          const SizedBox(width: 14),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  S.tr(lang, 'hof_info_title'),
                  style: const TextStyle(fontSize: 15.5, fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 4),
                Text(
                  S.tr(lang, 'hof_info_body'),
                  style: TextStyle(fontSize: 13, height: 1.4, color: pal.inkSecondary),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
