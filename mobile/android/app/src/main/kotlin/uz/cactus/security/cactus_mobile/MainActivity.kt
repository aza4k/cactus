package uz.cactus.security.cactus_mobile

import android.content.Context
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    // Flutter's HapticFeedback goes through View.performHapticFeedback, which phones skip
    // when the system "touch vibration" setting is off (the default on many Samsung and
    // Xiaomi phones). The game drives the vibrator directly so its own switch decides.
    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "cactus/vibrate")
            .setMethodCallHandler { call, result ->
                when (call.method) {
                    "pattern" -> {
                        val timings = (call.argument<List<Int>>("timings") ?: emptyList()).map { it.toLong() }
                        val amps = call.argument<List<Int>>("amplitudes") ?: emptyList()
                        result.success(vibrate(timings.toLongArray(), amps.toIntArray()))
                    }
                    else -> result.notImplemented()
                }
            }
    }

    private fun vibrator(): Vibrator? =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            (getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as? VibratorManager)?.defaultVibrator
        } else {
            @Suppress("DEPRECATION")
            getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator
        }

    /** timings: off/on pairs in ms starting with a delay; amplitudes 1..255 for each step. */
    private fun vibrate(timings: LongArray, amplitudes: IntArray): Boolean {
        val v = vibrator() ?: return false
        if (!v.hasVibrator() || timings.isEmpty()) return false
        return try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                val effect = if (v.hasAmplitudeControl() && amplitudes.size == timings.size) {
                    VibrationEffect.createWaveform(timings, amplitudes, -1)
                } else {
                    VibrationEffect.createWaveform(timings, -1)
                }
                v.vibrate(effect)
            } else {
                @Suppress("DEPRECATION")
                v.vibrate(timings, -1)
            }
            true
        } catch (e: Exception) {
            false
        }
    }
}
