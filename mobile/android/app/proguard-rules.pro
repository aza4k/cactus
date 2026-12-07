# Flutter embeds Play Core references for deferred components; this app does not use them.
-dontwarn com.google.android.play.core.**
# Keep plugin entry points used through reflection by the Flutter engine.
-keep class io.flutter.plugins.** { *; }
