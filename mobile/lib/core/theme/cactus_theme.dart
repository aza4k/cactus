import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

/// Cactus Design System - Dark Slate-Charcoal + Electric Acid-Lime (#A4F519)
/// with full high-contrast Light Mode support inside Settings.
class CactusColors {
  // Core Dark Surfaces (high legibility, zero muddy black)
  static const darkCanvas = Color(0xFF10171A);
  static const darkSurface1 = Color(0xFF22292C);
  static const darkSurface2 = Color(0xFF30373A);
  static const darkSurface3 = Color(0xFF3C4447);
  static const darkBorder = Color(0xFF353D40);
  static const darkInkPrimary = Color(0xFFFFFFFF);
  static const darkInkSecondary = Color(0xFFB6BDC0);
  static const darkInkMuted = Color(0xFF858D91);

  // Crisp Light Mode Surfaces
  static const lightCanvas = Color(0xFFF7F9F6);
  static const lightSurface1 = Color(0xFFFFFFFF);
  static const lightSurface2 = Color(0xFFEEF2EC);
  static const lightSurface3 = Color(0xFFE2E8DF);
  static const lightBorder = Color(0xFFD8E0D5);
  static const lightInkPrimary = Color(0xFF1D241F);
  static const lightInkSecondary = Color(0xFF525E56);
  static const lightInkMuted = Color(0xFF7A867E);

  // Signature Electric Acid-Lime Accent
  static const lime = Color(0xFFCCF33F);
  static const limeBright = Color(0xFFDCFF5A);
  static const limeDeepInk = Color(0xFF3E6B00);
  static const limeLip = Color(0xFF9CC21F);
  static const limeSubtle = Color(0x24CCF33F);
  static const limeCardTint = Color(0xFF283117);
  static const limeCardTintLight = Color(0xFFECF8D6);

  static const brand = lime;
  static const brandLip = limeLip;
  static const brandSubtle = limeSubtle;

  // Semantic Signals (Cardinal Red, Bee Gold, Macaw Sky)
  static const danger = Color(0xFFFF4B4B);
  static const warning = Color(0xFFFFC800);
  static const info = Color(0xFF1CB0F6);

  // Layer 2 Stat Colors
  // stat colours: green / purple / orange / red.
  static const statAwareness = Color(0xFF22C55E);
  static const statIntuition = Color(0xFFA855F7);
  static const statSpeed = Color(0xFFFF9600);
  static const statResilience = Color(0xFFEF4444);

  static Color rarityColor(String rarity) {
    switch (rarity.toLowerCase()) {
      case 'uncommon':
        return lime;
      case 'rare':
        return const Color(0xFF1CB0F6);
      case 'epic':
        return const Color(0xFFA855F7);
      case 'legendary':
        return const Color(0xFFFFC800);
      case 'mythic':
        return const Color(0xFFFF4B4B);
      default:
        return const Color(0xFF7D8997);
    }
  }

  static Color metalColor(String metal) {
    switch (metal.toLowerCase()) {
      case 'bronze':
        return const Color(0xFFD98A46);
      case 'silver':
        return const Color(0xFFD8DEE9);
      case 'gold':
        return const Color(0xFFFFC800);
      case 'platinum':
        return const Color(0xFF1CB0F6);
      case 'crown':
        return lime;
      default:
        return lime;
    }
  }
}

/// Theme-aware semantic palette so every widget works cleanly in both Dark and Light modes.
class CactusPalette {
  final bool isDark;
  final Color canvas;
  final Color surface1;
  final Color surface2;
  final Color surface3;
  final Color border;
  final Color inkPrimary;
  final Color inkSecondary;
  final Color inkMuted;
  final Color accent;
  final Color accentInk;
  final Color accentTint;
  final Color accentSubtle;

  const CactusPalette._({
    required this.isDark,
    required this.canvas,
    required this.surface1,
    required this.surface2,
    required this.surface3,
    required this.border,
    required this.inkPrimary,
    required this.inkSecondary,
    required this.inkMuted,
    required this.accent,
    required this.accentInk,
    required this.accentTint,
    required this.accentSubtle,
  });

  factory CactusPalette.of(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    if (dark) {
      return const CactusPalette._(
        isDark: true,
        canvas: CactusColors.darkCanvas,
        surface1: CactusColors.darkSurface1,
        surface2: CactusColors.darkSurface2,
        surface3: CactusColors.darkSurface3,
        border: CactusColors.darkBorder,
        inkPrimary: CactusColors.darkInkPrimary,
        inkSecondary: CactusColors.darkInkSecondary,
        inkMuted: CactusColors.darkInkMuted,
        accent: CactusColors.lime,
        accentInk: CactusColors.lime,
        accentTint: CactusColors.limeCardTint,
        accentSubtle: Color(0x24CCF33F),
      );
    }
    return const CactusPalette._(
      isDark: false,
      canvas: CactusColors.lightCanvas,
      surface1: CactusColors.lightSurface1,
      surface2: CactusColors.lightSurface2,
      surface3: CactusColors.lightSurface3,
      border: CactusColors.lightBorder,
      inkPrimary: CactusColors.lightInkPrimary,
      inkSecondary: CactusColors.lightInkSecondary,
      inkMuted: CactusColors.lightInkMuted,
      accent: CactusColors.lime,
      accentInk: CactusColors.limeDeepInk,
      accentTint: CactusColors.limeCardTintLight,
      accentSubtle: Color(0x3082D108),
    );
  }
}

class CactusTheme {
  /// Clean rounded tabular numbers (replaces coder monospace so numbers feel friendly & native).
  static TextStyle mono({
    double size = 13.5,
    FontWeight weight = FontWeight.w800,
    Color? color,
  }) {
    return GoogleFonts.inter(
      fontSize: size,
      fontWeight: weight,
      color: color,
      letterSpacing: 0.0,
      fontFeatures: const [FontFeature.tabularFigures()],
    );
  }

  static ThemeData build(Brightness brightness) {
    final isDark = brightness == Brightness.dark;
    final canvas = isDark ? CactusColors.darkCanvas : CactusColors.lightCanvas;
    final surface = isDark ? CactusColors.darkSurface1 : CactusColors.lightSurface1;
    final surface2 = isDark ? CactusColors.darkSurface2 : CactusColors.lightSurface2;
    final border = isDark ? CactusColors.darkBorder : CactusColors.lightBorder;
    final ink = isDark ? CactusColors.darkInkPrimary : CactusColors.lightInkPrimary;
    final inkSec = isDark ? CactusColors.darkInkSecondary : CactusColors.lightInkSecondary;

    final baseText = GoogleFonts.interTextTheme(
      isDark ? ThemeData.dark().textTheme : ThemeData.light().textTheme,
    ).apply(bodyColor: ink, displayColor: ink);

    return ThemeData(
      useMaterial3: true,
      brightness: brightness,
      fontFamily: GoogleFonts.inter().fontFamily,
      scaffoldBackgroundColor: canvas,
      colorScheme: ColorScheme(
        brightness: brightness,
        primary: CactusColors.lime,
        onPrimary: const Color(0xFF0E1208),
        secondary: CactusColors.statIntuition,
        onSecondary: Colors.white,
        error: CactusColors.danger,
        onError: Colors.white,
        surface: surface,
        onSurface: ink,
        surfaceContainerHighest: surface2,
        outline: border,
      ),
      textTheme: baseText.copyWith(
        headlineMedium: baseText.headlineMedium?.copyWith(
          fontWeight: FontWeight.w800,
          letterSpacing: 0.0,
        ),
        titleLarge: baseText.titleLarge?.copyWith(
          fontWeight: FontWeight.w800,
          letterSpacing: 0.0,
        ),
        titleMedium: baseText.titleMedium?.copyWith(
          fontWeight: FontWeight.w700,
          letterSpacing: 0.0,
        ),
        bodyLarge: baseText.bodyLarge?.copyWith(
          fontWeight: FontWeight.w400,
          letterSpacing: 0.0,
          height: 1.42,
        ),
        bodyMedium: baseText.bodyMedium?.copyWith(
          fontWeight: FontWeight.w400,
          letterSpacing: 0.0,
          height: 1.42,
        ),
        bodySmall: baseText.bodySmall?.copyWith(
          color: inkSec,
          fontWeight: FontWeight.w400,
          letterSpacing: 0.0,
          height: 1.38,
        ),
      ),
      dividerColor: border,
      appBarTheme: AppBarTheme(
        backgroundColor: canvas,
        foregroundColor: ink,
        elevation: 0,
        scrolledUnderElevation: 0,
        centerTitle: false,
        titleTextStyle: GoogleFonts.inter(
          fontSize: 19,
          fontWeight: FontWeight.w800,
          color: ink,
          letterSpacing: 0.0,
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: surface2,
        hintStyle: TextStyle(color: inkSec.withValues(alpha: 0.72), fontSize: 14.5),
        labelStyle: TextStyle(color: inkSec, fontSize: 14, fontWeight: FontWeight.w700),
        errorStyle: const TextStyle(
          color: CactusColors.danger,
          fontSize: 12.5,
          fontWeight: FontWeight.w700,
        ),
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 15),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: BorderSide(color: border, width: 1.6),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: BorderSide(color: border, width: 1.6),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: BorderSide(
            color: isDark ? CactusColors.lime : CactusColors.limeDeepInk,
            width: 2.0,
          ),
        ),
        errorBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: const BorderSide(color: CactusColors.danger, width: 1.6),
        ),
        focusedErrorBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: const BorderSide(color: CactusColors.danger, width: 2.0),
        ),
      ),
    );
  }
}
