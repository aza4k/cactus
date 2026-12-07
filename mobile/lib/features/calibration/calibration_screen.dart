import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_mascot.dart';
import '../../core/widgets/cactus_widgets.dart';
import '../../core/widgets/duo_widgets.dart';

/// Onboarding Survey Calibration .
class CalibrationScreen extends ConsumerStatefulWidget {
  const CalibrationScreen({super.key});

  @override
  ConsumerState<CalibrationScreen> createState() => _CalibrationScreenState();
}

class _CalibrationScreenState extends ConsumerState<CalibrationScreen> {
  Map<String, dynamic>? _questions;
  bool _loadFailed = false;
  int _step = 0;
  String? _q1Id;
  String? _q2Id;
  bool _submitting = false;

  static const _optionIcons = [
    (LucideIcons.sprout, CactusColors.lime),
    (LucideIcons.shieldCheck, Color(0xFF38BDF8)),
    (LucideIcons.radar, Color(0xFFA855F7)),
    (Icons.bolt_rounded, Color(0xFFFFC800)),
  ];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() => _loadFailed = false);
    try {
      final res = await ref
          .read(apiClientProvider)
          .dio
          .get('/api/v1/progression/calibration-config/');
      if (mounted) {
        final qs = Map<String, dynamic>.from(res.data['questions'] as Map);
        final q1Opts = (qs['q1'] as Map?)?['options'] as List?;
        final q2Opts = (qs['q2'] as Map?)?['options'] as List?;
        setState(() {
          _questions = qs;
          if (q1Opts != null && q1Opts.isNotEmpty) {
            _q1Id ??= (q1Opts.first as Map)['id'].toString();
          }
          if (q2Opts != null && q2Opts.isNotEmpty) {
            _q2Id ??= (q2Opts.first as Map)['id'].toString();
          }
          _loadFailed = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() => _loadFailed = true);
      }
    }
  }

  Future<void> _submit({bool skipDefaults = false}) async {
    if (_submitting) return;
    setState(() => _submitting = true);
    try {
      final res = await ref.read(apiClientProvider).dio.post(
        '/api/v1/progression/calibrate/',
        data: {
          'q1_id': skipDefaults ? 'aware' : (_q1Id ?? 'aware'),
          'q2_id': skipDefaults ? 'balanced' : (_q2Id ?? 'balanced'),
        },
      );
      final updatedUser = Map<String, dynamic>.from(res.data['user'] as Map);
      ref.read(authProvider.notifier).updateUserMap(updatedUser);
    } catch (_) {
      if (mounted) setState(() => _submitting = false);
    }
  }

  String _pickLocalized(Map<String, dynamic> map, String lang) {
    if (map[lang] is String) return map[lang] as String;
    if (map['prompt'] is Map) {
      final pm = Map<String, dynamic>.from(map['prompt'] as Map);
      return (pm[lang] ?? pm['uz'] ?? pm['en'] ?? '').toString();
    }
    if (map['label'] is Map) {
      final lm = Map<String, dynamic>.from(map['label'] as Map);
      return (lm[lang] ?? lm['uz'] ?? lm['en'] ?? '').toString();
    }
    return (map['uz'] ?? map['en'] ?? '').toString();
  }

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);
    final pal = CactusPalette.of(context);

    if (_loadFailed) {
      return Scaffold(
        body: SafeArea(
          child: Center(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const CactusMascot(mood: CactusMood.sad, size: 110),
                  const SizedBox(height: 14),
                  Text(
                    S.tr(lang, 'err_network_clean'),
                    textAlign: TextAlign.center,
                    style: TextStyle(fontSize: 14, color: pal.inkSecondary),
                  ),
                  const SizedBox(height: 18),
                  DuoButton(
                    label: S.tr(lang, 'retry'),
                    icon: LucideIcons.refreshCw,
                    compact: true,
                    onPressed: _load,
                  ),
                ],
              ),
            ),
          ),
        ),
      );
    }

    if (_questions == null) {
      return const Scaffold(
        body: Center(child: CircularProgressIndicator(color: CactusColors.lime)),
      );
    }

    final qKey = _step == 0 ? 'q1' : 'q2';
    final qMap = Map<String, dynamic>.from(_questions![qKey] as Map);
    final promptText = _pickLocalized(qMap, lang);
    final options = List<Map<String, dynamic>>.from(
      (qMap['options'] as List).map((e) => Map<String, dynamic>.from(e as Map)),
    );
    final selectedId = _step == 0 ? _q1Id : _q2Id;

    return Scaffold(
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 460),
            child: Padding(
              padding: const EdgeInsets.fromLTRB(20, 14, 20, 22),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  // 1. Top Survey Header: Back Arrow + Glossy Progress Bar + Skip
                  Row(
                    children: [
                      if (_step > 0) ...[
                        CactusPressable(
                          onTap: () => setState(() => _step = 0),
                          child: Padding(
                            padding: const EdgeInsets.only(right: 12),
                            child: Icon(
                              LucideIcons.arrowLeft,
                              size: 22,
                              color: pal.inkMuted,
                            ),
                          ),
                        ),
                      ],
                      Expanded(
                        child: DuoProgressBar(
                          value: (_step + 1) / 2,
                          fillColor: const Color(0xFFFFC800),
                          height: 16,
                        ),
                      ),
                      const SizedBox(width: 12),
                      CactusPressable(
                        onTap:
                            _submitting ? null : () => _submit(skipDefaults: true),
                        child: Text(
                          S.tr(lang, 'skip'),
                          style: TextStyle(
                            fontSize: 13,
                            fontWeight: FontWeight.w800,
                            color: pal.inkMuted,
                          ),
                        ),
                      ),
                    ],
                  ),

                  const SizedBox(height: 20),

                  // 2. Animated Cactus Mascot + Speech Bubble Question
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.center,
                    children: [
                      CactusMascot(
                        mood: _step == 0
                            ? CactusMood.wave
                            : CactusMood.happy,
                        size: 92,
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: AnimatedSwitcher(
                          duration: const Duration(milliseconds: 220),
                          child: DuoSpeechBubble(
                            key: ValueKey('cal_q_$_step'),
                            text: promptText,
                          ),
                        ),
                      ),
                    ],
                  ),

                  const SizedBox(height: 18),

                  // 3. Tactile 3D Option Cards
                  Expanded(
                    child: ListView.separated(
                      itemCount: options.length,
                      separatorBuilder: (_, _) => const SizedBox(height: 10),
                      itemBuilder: (context, i) {
                        final opt = options[i];
                        final oid = opt['id'].toString();
                        final optLabel = _pickLocalized(opt, lang);
                        final isSel = oid == selectedId;
                        final iconPair = _optionIcons[i % _optionIcons.length];

                        return DuoOptionTile(
                          selected: isSel,
                          leading: Container(
                            width: 40,
                            height: 40,
                            decoration: BoxDecoration(
                              color: iconPair.$2.withValues(alpha: 0.16),
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: Icon(
                              iconPair.$1,
                              size: 20,
                              color: iconPair.$2,
                            ),
                          ),
                          title: optLabel,
                          onTap: () {
                            setState(() {
                              if (_step == 0) {
                                _q1Id = oid;
                              } else {
                                _q2Id = oid;
                              }
                            });
                          },
                        );
                      },
                    ),
                  ),

                  const SizedBox(height: 12),

                  // 4. Bottom Full-Width 3D `CONTINUE` Button
                  DuoButton(
                    label: _step == 0
                        ? S.tr(lang, 'next_step')
                        : S.tr(lang, 'calibration_btn'),
                    loading: _submitting,
                    onPressed: selectedId == null
                        ? null
                        : () {
                            if (_step == 0) {
                              setState(() => _step = 1);
                            } else {
                              _submit();
                            }
                          },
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
