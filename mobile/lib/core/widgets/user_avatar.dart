import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../l10n/strings.dart';
import '../state/app_providers.dart';
import '../theme/cactus_theme.dart';

/// Preset profile pictures (assets/avatars/avatar_01..12.png, DiceBear Notionists, CC0).
/// The server stores the choice as `avatar_seed = "avatar-NN"`. Older accounts that still have
/// a legacy seed are mapped deterministically to one of the presets.
class UserAvatars {
  static const int count = 12;

  static String seedFor(int index) => 'avatar-${index.toString().padLeft(2, '0')}';

  static int indexFor(String? seed) {
    final s = (seed ?? '').trim();
    final m = RegExp(r'^avatar-(\d{2})$').firstMatch(s);
    if (m != null) {
      final n = int.parse(m.group(1)!);
      if (n >= 1 && n <= count) return n;
    }
    final hash = (s.isEmpty ? 'cactus' : s)
        .codeUnits
        .fold<int>(17, (acc, c) => (acc * 31 + c) & 0x7fffffff);
    return hash % count + 1;
  }

  static String assetFor(String? seed) =>
      'assets/avatars/avatar_${indexFor(seed).toString().padLeft(2, '0')}.png';
}

/// Round player avatar built from the preset pictures.
class UserAvatar extends StatelessWidget {
  final String? seed;
  final double size;
  final Color? borderColor;

  const UserAvatar({super.key, this.seed, this.size = 40, this.borderColor});

  @override
  Widget build(BuildContext context) {
    final pal = CactusPalette.of(context);
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: pal.surface2,
        border: borderColor == null
            ? null
            : Border.all(color: borderColor!, width: 2),
      ),
      child: ClipOval(
        child: Image.asset(
          UserAvatars.assetFor(seed),
          width: size,
          height: size,
          fit: BoxFit.cover,
          filterQuality: FilterQuality.medium,
        ),
      ),
    );
  }
}

/// Bottom sheet with the 12 presets. Saves immediately on tap.
Future<void> showAvatarPicker(BuildContext context, WidgetRef ref) async {
  await showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    backgroundColor: Colors.transparent,
    builder: (ctx) => const _AvatarPickerSheet(),
  );
}

class _AvatarPickerSheet extends ConsumerStatefulWidget {
  const _AvatarPickerSheet();

  @override
  ConsumerState<_AvatarPickerSheet> createState() => _AvatarPickerSheetState();
}

class _AvatarPickerSheetState extends ConsumerState<_AvatarPickerSheet> {
  int? _saving;

  Future<void> _pick(int index) async {
    setState(() => _saving = index);
    final ok = await ref
        .read(authProvider.notifier)
        .updateProfile(avatarSeed: UserAvatars.seedFor(index));
    if (!mounted) return;
    setState(() => _saving = null);
    if (ok) Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);
    final pal = CactusPalette.of(context);
    final current = UserAvatars.indexFor(
      ref.watch(authProvider).user?['avatar_seed']?.toString(),
    );

    return Container(
      padding: const EdgeInsets.fromLTRB(20, 12, 20, 20),
      decoration: BoxDecoration(
        color: pal.surface1,
        borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
        border: Border.all(color: pal.border),
      ),
      child: SafeArea(
        top: false,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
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
              S.tr(lang, 'avatar_pick_title'),
              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 16),
            GridView.builder(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              itemCount: UserAvatars.count,
              gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: 4,
                mainAxisSpacing: 14,
                crossAxisSpacing: 14,
              ),
              itemBuilder: (_, i) {
                final idx = i + 1;
                final selected = idx == current;
                return GestureDetector(
                  onTap: _saving != null ? null : () => _pick(idx),
                  child: Stack(
                    alignment: Alignment.center,
                    children: [
                      AnimatedContainer(
                        duration: const Duration(milliseconds: 150),
                        padding: const EdgeInsets.all(3),
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          border: Border.all(
                            color: selected ? pal.accentInk : Colors.transparent,
                            width: 3,
                          ),
                        ),
                        child: LayoutBuilder(
                          builder: (_, c) => UserAvatar(
                            seed: UserAvatars.seedFor(idx),
                            size: c.maxWidth,
                          ),
                        ),
                      ),
                      if (_saving == idx)
                        const SizedBox(
                          width: 22,
                          height: 22,
                          child: CircularProgressIndicator(strokeWidth: 2.5),
                        )
                      else if (selected)
                        Positioned(
                          right: 0,
                          bottom: 0,
                          child: Container(
                            padding: const EdgeInsets.all(3),
                            decoration: BoxDecoration(
                              color: pal.accentInk,
                              shape: BoxShape.circle,
                            ),
                            child: Icon(
                              LucideIcons.check,
                              size: 12,
                              color: pal.surface1,
                            ),
                          ),
                        ),
                    ],
                  ),
                );
              },
            ),
          ],
        ),
      ),
    );
  }
}
