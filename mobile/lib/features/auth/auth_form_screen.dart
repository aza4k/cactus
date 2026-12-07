import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import '../../core/l10n/strings.dart';
import '../../core/state/app_providers.dart';
import '../../core/theme/cactus_theme.dart';
import '../../core/widgets/cactus_mascot.dart';
import '../../core/widgets/cactus_widgets.dart';
import '../../core/widgets/duo_widgets.dart';

/// Sign In / Sign Up Screen with Animated Cactus Mascot Companion.
class AuthFormScreen extends ConsumerStatefulWidget {
  final bool initialRegister;
  final bool upgradeGuest;

  const AuthFormScreen({
    super.key,
    required this.initialRegister,
    this.upgradeGuest = false,
  });

  @override
  ConsumerState<AuthFormScreen> createState() => _AuthFormScreenState();
}

class _AuthFormScreenState extends ConsumerState<AuthFormScreen> {
  final _formKey = GlobalKey<FormState>();
  late bool _isRegister;
  bool _obscurePass = true;
  bool _showOrgCode = false;

  final _userCtrl = TextEditingController();
  final _emailCtrl = TextEditingController();
  final _passCtrl = TextEditingController();
  final _orgCtrl = TextEditingController();

  @override
  void initState() {
    super.initState();
    _isRegister = widget.upgradeGuest ? true : widget.initialRegister;
    Future.microtask(() => ref.read(authProvider.notifier).clearError());
  }

  @override
  void dispose() {
    _userCtrl.dispose();
    _emailCtrl.dispose();
    _passCtrl.dispose();
    _orgCtrl.dispose();
    super.dispose();
  }

  void _switchMode(bool register) {
    if (_isRegister == register) return;
    ref.read(authProvider.notifier).clearError();
    setState(() => _isRegister = register);
  }

  Future<void> _submit() async {
    FocusScope.of(context).unfocus();
    if (!(_formKey.currentState?.validate() ?? false)) return;

    final notifier = ref.read(authProvider.notifier);
    bool ok;
    if (_isRegister) {
      ok = await notifier.register(
        username: _userCtrl.text.trim(),
        email: _emailCtrl.text.trim(),
        password: _passCtrl.text,
        inviteCode: _orgCtrl.text.trim(),
      );
    } else {
      ok = await notifier.login(_userCtrl.text.trim(), _passCtrl.text);
    }

    if (ok && mounted) {
      Navigator.of(context).popUntil((route) => route.isFirst);
    }
  }

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(localeProvider);
    final auth = ref.watch(authProvider);
    final pal = CactusPalette.of(context);
    final emailRegex = RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$');

    return Scaffold(
      appBar: AppBar(
        leading: IconButton(
          icon: const Icon(LucideIcons.arrowLeft, size: 20),
          onPressed: () => Navigator.pop(context),
        ),
        title: Text(
          widget.upgradeGuest
              ? S.tr(lang, 'link_account_btn')
              : (_isRegister
                  ? S.tr(lang, 'create_account')
                  : S.tr(lang, 'sign_in')),
        ),
      ),
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 460),
            child: SingleChildScrollView(
              padding: const EdgeInsets.fromLTRB(22, 8, 22, 28),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    // Cactus Mascot + Speech Bubble Header
                    Row(
                      children: [
                        CactusMascot(
                          mood: auth.error != null
                              ? CactusMood.warning
                              : (_isRegister
                                  ? CactusMood.wave
                                  : CactusMood.shield),
                          size: 82,
                        ),
                        const SizedBox(width: 8),
                        Expanded(
                          child: DuoSpeechBubble(
                            text: widget.upgradeGuest
                                ? S.tr(lang, 'guest_upgrade_sub')
                                : (_isRegister
                                    ? S.tr(lang, 'auth_welcome_sub_reg')
                                    : S.tr(lang, 'auth_welcome_sub_login')),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 20),

                    if (!widget.upgradeGuest) ...[
                      Container(
                        padding: const EdgeInsets.all(4),
                        decoration: BoxDecoration(
                          color: pal.surface1,
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(color: pal.border),
                        ),
                        child: Row(
                          children: [
                            Expanded(
                              child: GestureDetector(
                                onTap: () => _switchMode(false),
                                child: AnimatedContainer(
                                  duration: const Duration(milliseconds: 180),
                                  padding:
                                      const EdgeInsets.symmetric(vertical: 11),
                                  decoration: BoxDecoration(
                                    color: !_isRegister
                                        ? CactusColors.lime
                                        : Colors.transparent,
                                    borderRadius: BorderRadius.circular(12),
                                  ),
                                  alignment: Alignment.center,
                                  child: Text(
                                    S.tr(lang, 'sign_in'),
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                    style: TextStyle(
                                      fontSize: 13.5,
                                      fontWeight: FontWeight.w800,
                                      color: !_isRegister
                                          ? const Color(0xFF0E1109)
                                          : pal.inkSecondary,
                                    ),
                                  ),
                                ),
                              ),
                            ),
                            Expanded(
                              child: GestureDetector(
                                onTap: () => _switchMode(true),
                                child: AnimatedContainer(
                                  duration: const Duration(milliseconds: 180),
                                  padding:
                                      const EdgeInsets.symmetric(vertical: 11),
                                  decoration: BoxDecoration(
                                    color: _isRegister
                                        ? CactusColors.lime
                                        : Colors.transparent,
                                    borderRadius: BorderRadius.circular(12),
                                  ),
                                  alignment: Alignment.center,
                                  child: Text(
                                    S.tr(lang, 'create_account'),
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                    style: TextStyle(
                                      fontSize: 13.5,
                                      fontWeight: FontWeight.w800,
                                      color: _isRegister
                                          ? const Color(0xFF0E1109)
                                          : pal.inkSecondary,
                                    ),
                                  ),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 18),
                    ],

                    TextFormField(
                      controller: _userCtrl,
                      textInputAction: TextInputAction.next,
                      autocorrect: false,
                      decoration: InputDecoration(
                        labelText: _isRegister
                            ? S.tr(lang, 'username')
                            : S.tr(lang, 'identifier_hint'),
                        prefixIcon: const Icon(LucideIcons.user, size: 18),
                      ),
                      validator: (v) {
                        final val = (v ?? '').trim();
                        if (val.isEmpty) return S.tr(lang, 'err_field_required');
                        if (_isRegister && val.length < 3) {
                          return S.tr(lang, 'err_username_short');
                        }
                        return null;
                      },
                    ),

                    if (_isRegister) ...[
                      const SizedBox(height: 14),
                      TextFormField(
                        controller: _emailCtrl,
                        keyboardType: TextInputType.emailAddress,
                        textInputAction: TextInputAction.next,
                        autocorrect: false,
                        decoration: InputDecoration(
                          labelText: S.tr(lang, 'email'),
                          prefixIcon: const Icon(LucideIcons.mail, size: 18),
                        ),
                        validator: (v) {
                          final val = (v ?? '').trim();
                          if (val.isEmpty) {
                            return S.tr(lang, 'err_field_required');
                          }
                          if (!emailRegex.hasMatch(val)) {
                            return S.tr(lang, 'err_email_invalid');
                          }
                          return null;
                        },
                      ),
                    ],

                    const SizedBox(height: 14),
                    TextFormField(
                      controller: _passCtrl,
                      obscureText: _obscurePass,
                      textInputAction: (_isRegister && _showOrgCode)
                          ? TextInputAction.next
                          : TextInputAction.done,
                      onFieldSubmitted: (_) {
                        if (!(_isRegister && _showOrgCode)) _submit();
                      },
                      decoration: InputDecoration(
                        labelText: S.tr(lang, 'password'),
                        prefixIcon: const Icon(LucideIcons.lock, size: 18),
                        suffixIcon: IconButton(
                          icon: Icon(
                            _obscurePass ? LucideIcons.eye : LucideIcons.eyeOff,
                            size: 18,
                            color: pal.inkMuted,
                          ),
                          onPressed: () =>
                              setState(() => _obscurePass = !_obscurePass),
                        ),
                      ),
                      validator: (v) {
                        final val = v ?? '';
                        if (val.isEmpty) return S.tr(lang, 'err_field_required');
                        if (_isRegister && val.length < 6) {
                          return S.tr(lang, 'err_password_short');
                        }
                        return null;
                      },
                    ),

                    if (_isRegister) ...[
                      const SizedBox(height: 14),
                      if (!_showOrgCode)
                        Align(
                          alignment: Alignment.centerLeft,
                          child: CactusPressable(
                            onTap: () => setState(() => _showOrgCode = true),
                            child: Padding(
                              padding: const EdgeInsets.symmetric(vertical: 4),
                              child: Row(
                                mainAxisSize: MainAxisSize.min,
                                children: [
                                  Icon(
                                    LucideIcons.building2,
                                    size: 15,
                                    color: pal.accentInk,
                                  ),
                                  const SizedBox(width: 6),
                                  Text(
                                    S.tr(lang, 'org_code_toggle'),
                                    style: TextStyle(
                                      fontSize: 13,
                                      fontWeight: FontWeight.w700,
                                      color: pal.accentInk,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ),
                        )
                      else
                        TextFormField(
                          controller: _orgCtrl,
                          textCapitalization: TextCapitalization.characters,
                          textInputAction: TextInputAction.done,
                          onFieldSubmitted: (_) => _submit(),
                          decoration: InputDecoration(
                            labelText: S.tr(lang, 'org_code_hint'),
                            prefixIcon: Icon(
                              LucideIcons.building2,
                              size: 18,
                              color: pal.accentInk,
                            ),
                          ),
                        ),
                    ],

                    if (auth.error != null) ...[
                      const SizedBox(height: 16),
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 14,
                          vertical: 11,
                        ),
                        decoration: BoxDecoration(
                          color: CactusColors.danger.withValues(alpha: 0.12),
                          borderRadius: BorderRadius.circular(14),
                          border: Border.all(
                            color: CactusColors.danger.withValues(alpha: 0.4),
                          ),
                        ),
                        child: Row(
                          children: [
                            const Icon(
                              LucideIcons.circleAlert,
                              size: 17,
                              color: CactusColors.danger,
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: Text(
                                auth.error!,
                                style: const TextStyle(
                                  fontSize: 13,
                                  fontWeight: FontWeight.w600,
                                  color: CactusColors.danger,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],

                    const SizedBox(height: 24),

                    DuoButton(
                      label: widget.upgradeGuest
                          ? S.tr(lang, 'link_account_btn')
                          : (_isRegister
                              ? S.tr(lang, 'create_account')
                              : S.tr(lang, 'sign_in')),
                      loading: auth.busy,
                      onPressed: _submit,
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
