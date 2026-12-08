import hashlib
import json
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase
from rest_framework.test import APITestCase

from apps.progression.models import PlayerProfile

from .personas import VOICE_PERSONAS, line_ids, line_text

VOICE_ASSETS = Path(settings.BASE_DIR).parent / "mobile" / "assets" / "voice"


class ScriptedCallTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        from django.core.management import call_command

        call_command("seed_cactus")

    def setUp(self):
        self.user = get_user_model().objects.create_user(username="caller_target", password="x-Test-123")
        self.client.force_authenticate(self.user)

    def _start(self):
        res = self.client.post("/api/v1/voice/start/", {"language": "en", "bundled_audio": True}, format="json")
        self.assertEqual(res.status_code, 201)
        return res.data

    def test_call_needs_no_ai_or_server_speech(self):
        with mock.patch("apps.voice_sim.views.tts_audio_url") as tts:
            start = self._start()
            self.assertEqual(start["line_id"], "opening")
            self.assertIsNone(start["audio_url"])
            url = f"/api/v1/voice/{start['voice_session_id']}/turn/"
            ids = []
            for _ in range(4):
                turn = self.client.post(
                    url, {"action": "speech", "transcript": "No.", "bundled_audio": True}, format="json"
                ).data
                ids.append(turn["line_id"])
                self.assertEqual(turn["reply"], line_text(start["persona_code"], "en", turn["line_id"]))
            tool = self.client.post(url, {"action": "tool_callback", "bundled_audio": True}, format="json").data
            tts.assert_not_called()
        self.assertEqual(ids, ["esc1", "esc2", "esc3", "esc1"])
        self.assertEqual(tool["line_id"], "tool_callback")

    def test_exposed_call_checks_achievements(self):
        PlayerProfile.objects.update_or_create(user=self.user, defaults={"urgency_wins_count": 19})
        start = self._start()
        res = self.client.post(
            f"/api/v1/voice/{start['voice_session_id']}/turn/", {"action": "expose_scam"}, format="json"
        )
        self.assertIn("pressure_cooker", [a["code"] for a in res.data["newly_unlocked_achievements"]])

    def test_reasons_are_graded(self):
        from .personas import RED_FLAGS, score_reasons

        for persona, flags in RED_FLAGS.items():
            self.assertEqual(score_reasons(persona, flags)["grade"], 3, persona)
            self.assertEqual(score_reasons(persona, [])["grade"], 1, persona)
            self.assertEqual(score_reasons(persona, ["polite"])["wrong"], ["polite"], persona)

    def test_hang_up_reports_flags_and_check(self):
        from .personas import RED_FLAGS

        start = self._start()
        self.assertIn("polite", start["flag_options"])
        url = f"/api/v1/voice/{start['voice_session_id']}/turn/"
        self.client.post(url, {"action": "tool_callback", "bundled_audio": True}, format="json")
        res = self.client.post(
            url, {"action": "expose_scam", "reasons": RED_FLAGS[start["persona_code"]]}, format="json"
        ).data
        self.assertEqual(res["flags"]["grade"], 3)
        self.assertTrue(res["verified"])


class BundledVoiceAssetsTests(SimpleTestCase):
    def test_every_line_has_an_up_to_date_recording(self):
        manifest = json.loads((VOICE_ASSETS / "manifest.json").read_text())
        for persona in VOICE_PERSONAS:
            for lang in ("uz", "ru", "en"):
                for lid in line_ids(persona, lang):
                    key = f"{persona}_{lang}_{lid}"
                    self.assertTrue((VOICE_ASSETS / f"{key}.mp3").exists(), key)
                    digest = hashlib.sha1(line_text(persona, lang, lid).encode()).hexdigest()[:12]
                    self.assertEqual(manifest.get(key), digest, f"{key}: text changed, re-record it")
