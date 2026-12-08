import 'dart:ui' show Color;

import 'package:flutter/foundation.dart';
import 'package:flutter/scheduler.dart' show SchedulerBinding;
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:timezone/data/latest.dart' as tzdata;
import 'package:timezone/timezone.dart' as tz;

import '../l10n/strings.dart';

/// Local reminders in the app's language. Each app open reschedules them from tomorrow,
/// so a reminder only shows on days the player did not open Cactus.
class Reminders {
  Reminders._();

  static final _plugin = FlutterLocalNotificationsPlugin();
  static bool _ready = false;
  static String? _syncedKey;

  static const _days = 14;
  static const _messages = 8;
  static const _baseId = 700;

  static const _channel = AndroidNotificationDetails(
    'cactus_reminders',
    'Reminders',
    channelDescription: 'Daily practice reminders',
    importance: Importance.defaultImportance,
    priority: Priority.defaultPriority,
    icon: 'ic_stat_cactus',
    color: Color(0xFFB4E64B),
  );

  static Future<bool> _init() async {
    if (_ready) return true;
    if (kIsWeb || defaultTargetPlatform != TargetPlatform.android) return false;
    tzdata.initializeTimeZones();
    await _plugin.initialize(
      settings: const InitializationSettings(
        android: AndroidInitializationSettings('ic_stat_cactus'),
      ),
    );
    _ready = true;
    return true;
  }

  /// Asks for the notification permission (Android 13+) and plans the next two weeks.
  static Future<void> sync(String lang) async {
    final now = DateTime.now();
    final key = '$lang-${now.year}-${now.month}-${now.day}';
    if (_syncedKey == key) return;
    _syncedKey = key;
    try {
      // Called from build(): wait until the first screen is on, so Android has an
      // activity to show the permission dialog over.
      await SchedulerBinding.instance.endOfFrame;
      if (!await _init()) return;
      await _plugin
          .resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>()
          ?.requestNotificationsPermission();
      for (var i = 0; i < _days; i++) {
        await _plugin.cancel(id: _baseId + i);
      }
      for (var i = 0; i < _days; i++) {
        final day = DateTime(now.year, now.month, now.day + 1 + i);
        // Evenings between 18:30 and 19:30, a little different every day.
        final at = day.add(Duration(hours: 18, minutes: 30 + (i * 17) % 60));
        final msg = (now.day + i) % _messages + 1;
        await _plugin.zonedSchedule(
          id: _baseId + i,
          title: 'Cactus',
          body: S.tr(lang, 'notif_$msg'),
          scheduledDate: tz.TZDateTime.from(at, tz.UTC),
          notificationDetails: const NotificationDetails(android: _channel),
          androidScheduleMode: AndroidScheduleMode.inexactAllowWhileIdle,
        );
      }
    } catch (e) {
      _syncedKey = null;
      debugPrint('Reminders: $e');
    }
  }

  /// No reminders after logout.
  static Future<void> clear() async {
    _syncedKey = null;
    try {
      if (!await _init()) return;
      for (var i = 0; i < _days; i++) {
        await _plugin.cancel(id: _baseId + i);
      }
    } catch (_) {}
  }
}
