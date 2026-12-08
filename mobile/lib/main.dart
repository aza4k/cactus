import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'core/notifications/reminders.dart';
import 'core/state/app_providers.dart';
import 'core/theme/cactus_theme.dart';
import 'core/widgets/cactus_widgets.dart';
import 'features/achievements/trophies_cabinet_screen.dart';
import 'features/auth/welcome_auth_screen.dart';
import 'features/calibration/calibration_screen.dart';
import 'features/home/home_command_screen.dart';
import 'features/pet/cactus_pet_screen.dart';
import 'features/profile/dossier_profile_screen.dart';
import 'features/rankings/rankings_screen.dart';
import 'features/tournaments/tournaments_arena_screen.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const ProviderScope(child: CactusEnterpriseApp()));
}

class _NoScrollbarBehavior extends MaterialScrollBehavior {
  const _NoScrollbarBehavior();

  @override
  Widget buildScrollbar(
    BuildContext context,
    Widget child,
    ScrollableDetails details,
  ) {
    return child;
  }
}

class CactusEnterpriseApp extends ConsumerWidget {
  const CactusEnterpriseApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final themeMode = ref.watch(themeModeProvider);
    final auth = ref.watch(authProvider);
    final lang = ref.watch(localeProvider);
    // Reminders follow the app language; reopening the app moves them to tomorrow.
    if (auth.isLoggedIn) Reminders.sync(lang);

    return MaterialApp(
      title: 'Cactus',
      debugShowCheckedModeBanner: false,
      scrollBehavior: const _NoScrollbarBehavior(),
      theme: CactusTheme.build(Brightness.light),
      darkTheme: CactusTheme.build(Brightness.dark),
      themeMode: themeMode,
      builder: (context, child) {
        // Responsive: the app always uses the full screen. On tablets (shortest side >= 600)
        // text and controls scale up slightly; each screen centers its own content column.
        final mq = MediaQuery.of(context);
        final isTablet = mq.size.shortestSide >= 600;
        final app = Stack(children: [?child, const TrophyUnlockOverlay()]);
        if (!isTablet) return app;
        return MediaQuery(
          data: mq.copyWith(
            textScaler: TextScaler.linear(mq.textScaler.scale(1.0) * 1.12),
          ),
          child: app,
        );
      },
      home: auth.initializing
          ? const Scaffold(
              body: Center(
                child: CircularProgressIndicator(color: CactusColors.lime),
              ),
            )
          : (!auth.isLoggedIn
                ? const WelcomeAuthScreen()
                : (auth.needsCalibrationQuestions
                      ? const CalibrationScreen()
                      : const MainShellScreen())),
    );
  }
}

final shellTabProvider = StateProvider<int>((ref) => 0);

class MainShellScreen extends ConsumerWidget {
  const MainShellScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final lang = ref.watch(localeProvider);
    final tabIndex = ref.watch(shellTabProvider);

    const pages = [
      HomeCommandScreen(),
      RankingsScreen(),
      CactusPetScreen(),
      TournamentsArenaScreen(),
      DossierProfileScreen(),
    ];

    final safeIndex = tabIndex.clamp(0, pages.length - 1);
    const maxContentWidth = 640.0;
    // Index 4 (Profile) opens from the Home avatar and has no bottom-nav item; system back returns Home.
    return PopScope(
      canPop: safeIndex == 0,
      onPopInvokedWithResult: (didPop, _) {
        if (!didPop) ref.read(shellTabProvider.notifier).state = 0;
      },
      child: Scaffold(
        body: SafeArea(
          bottom: false,
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: maxContentWidth),
              child: IndexedStack(index: safeIndex, children: pages),
            ),
          ),
        ),
        bottomNavigationBar: Center(
          heightFactor: 1,
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: maxContentWidth),
            child: CactusBottomNavBar(
              currentIndex: safeIndex,
              lang: lang,
              onSelect: (idx) =>
                  ref.read(shellTabProvider.notifier).state = idx,
            ),
          ),
        ),
      ),
    );
  }
}
