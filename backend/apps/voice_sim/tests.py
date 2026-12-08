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


class PhoneTaskScriptTests(APITestCase):
    """Phone-call tasks follow a fixed script, so every caller line has a recording in the app."""

    @classmethod
    def setUpTestData(cls):
        from django.core.management import call_command

        call_command("seed_cactus")

    def setUp(self):
        from apps.scenarios.models import ScenarioTemplate

        self.user = get_user_model().objects.create_user(username="task_caller", password="x-Test-123")
        self.client.force_authenticate(self.user)
        self.template = ScenarioTemplate.objects.get(slug="u2-call-sms-code")

    def test_script_runs_to_the_end_without_ai_and_then_the_line_is_closed(self):
        from apps.scenarios.call_scripts import CALL_STAGES

        script = CALL_STAGES["u2-call-sms-code"]["en"]
        start = self.client.post(
            "/api/v1/game/start/", {"template_id": str(self.template.id), "language": "en"}, format="json"
        )
        sid = start.data["session"]["session_id"]
        self.assertEqual(start.data["session"]["current_choices"], script[0][1])
        with mock.patch("apps.gameplay.views.generate_counterparty_turn") as ai:
            for i, row in enumerate(script):
                reply = row[2] if i == 0 else row[1]
                res = self.client.post(
                    f"/api/v1/game/{sid}/action/", {"input_text": "No.", "language": "en"}, format="json"
                )
                self.assertEqual(res.data["session"]["turns"][-1]["counterparty_reply"], reply)
            ai.assert_not_called()
        self.assertEqual(res.data["session"]["current_choices"], [])
        ended = self.client.post(f"/api/v1/game/{sid}/action/", {"input_text": "Hello?", "language": "en"}, format="json")
        self.assertTrue(ended.data["extra"]["call_ended"])

    def test_every_caller_line_is_recorded_for_the_app(self):
        from apps.voice_sim.management.commands.record_call_lines import call_lines

        tasks_dir = VOICE_ASSETS / "tasks"
        for digest, params in call_lines():
            self.assertTrue((tasks_dir / f"{digest}.mp3").exists(), f"re-record: {params['text']}")

    def test_audio_address_carries_the_recording_digest_without_stage_directions(self):
        from apps.voice_sim.tts_service import line_digest

        start = self.client.post(
            "/api/v1/game/start/", {"template_id": str(self.template.id), "language": "en"}, format="json"
        )
        opening = start.data["session"]["turns"][0]["counterparty_reply"]
        digest, _ = line_digest(opening, lang="en", urgent=True, speaker=self.template.counterparty_name)
        self.assertIn(digest, start.data["session"]["latest_audio_url"])
