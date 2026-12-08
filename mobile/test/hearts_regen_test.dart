import 'package:cactus_mobile/core/state/app_providers.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

Future<CactusCompanionNotifier> _load(Map<String, Object> prefs) async {
  SharedPreferences.setMockInitialValues(prefs);
  final n = CactusCompanionNotifier();
  await Future<void>.delayed(Duration.zero);
  await Future<void>.delayed(Duration.zero);
  return n;
}

int _ago(Duration d) => DateTime.now().subtract(d).millisecondsSinceEpoch;

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  const regen = CactusCompanionNotifier.heartRegen;

  test('a lost heart starts the 4-hour clock', () async {
    final n = await _load({});
    expect(n.state.hearts, 5);
    expect(n.state.nextHeartAt, isNull);
    await n.loseHeart();
    expect(n.state.hearts, 4);
    final wait = n.state.nextHeartAt!.difference(DateTime.now());
    expect(wait.inMinutes, closeTo(regen.inMinutes, 1));
    n.dispose();
  });

  test('hearts come back one per 4 hours while the app was closed', () async {
    // 1 heart, the next one was due 9 hours ago: 3 hearts back, next in ~3 hours.
    final n = await _load({'cactus_hearts': 1, 'cactus_hearts_next_at': _ago(const Duration(hours: 9))});
    expect(n.state.hearts, 4);
    final wait = n.state.nextHeartAt!.difference(DateTime.now());
    expect(wait.inMinutes, closeTo(const Duration(hours: 3).inMinutes, 1));
    n.dispose();
  });

  test('never above the maximum, and the clock stops when full', () async {
    final n = await _load({'cactus_hearts': 2, 'cactus_hearts_next_at': _ago(const Duration(days: 3))});
    expect(n.state.hearts, 5);
    expect(n.state.nextHeartAt, isNull);
    n.dispose();
  });

  test('players stuck at 0 from older versions start regenerating', () async {
    final n = await _load({'cactus_hearts': 0});
    expect(n.state.hearts, 0);
    expect(n.state.nextHeartAt, isNotNull);
    n.dispose();
  });

  test('a second loss does not reset the running clock', () async {
    final due = DateTime.now().add(const Duration(hours: 1));
    final n = await _load({'cactus_hearts': 4, 'cactus_hearts_next_at': due.millisecondsSinceEpoch});
    await n.loseHeart();
    expect(n.state.hearts, 3);
    expect(n.state.nextHeartAt!.millisecondsSinceEpoch, due.millisecondsSinceEpoch);
    n.dispose();
  });
}
