from unittest import mock

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from apps.progression.engine import get_or_create_profile

from .models import CompanionMessage
from .tiers import level_for


class CompanionTiersTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="pet_owner", password="x-Test-123")
        self.profile = get_or_create_profile(self.user)
        self.client.force_authenticate(self.user)

    def _rep(self, value):
        self.profile.reputation = value
        self.profile.save()

    def test_levels_follow_reputation(self):
        self.assertEqual(level_for(0)["level"], 0)
        self.assertEqual(level_for(21)["level"], 1)
        self.assertEqual(level_for(41)["level"], 2)
        self.assertEqual(level_for(71)["level"], 3)
        self.assertEqual(level_for(91)["level"], 4)
        self.assertEqual(level_for(30, hall_of_fame=True)["level"], 4)

    def test_chat_locked_below_first_level(self):
        self._rep(12)
        r = self.client.post("/api/v1/companion/chat/", {"text": "hi", "mode": "chat"}, format="json")
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.json()["next_level_rep"], 21)

    @mock.patch("apps.companion.ai.get_active_gemini_key", return_value="")
    def test_chat_works_and_check_needs_level_two(self, _key):
        self._rep(25)
        r = self.client.post("/api/v1/companion/chat/", {"text": "hi", "mode": "chat"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["message"]["role"], "pet")
        r = self.client.post("/api/v1/companion/chat/", {"text": "msg", "mode": "check"}, format="json")
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.json()["detail"], "ability_locked")

    @mock.patch("apps.companion.ai.get_active_gemini_key", return_value="")
    def test_daily_limit(self, _key):
        self._rep(25)  # level 1: 15 per day
        for _ in range(15):
            CompanionMessage.objects.create(user=self.user, role="user", text="x")
        r = self.client.post("/api/v1/companion/chat/", {"text": "hi", "mode": "chat"}, format="json")
        self.assertEqual(r.status_code, 429)

    @mock.patch("apps.companion.ai.get_active_gemini_key", return_value="")
    def test_clear_hides_history_but_keeps_budget(self, _key):
        self._rep(25)
        self.client.post("/api/v1/companion/chat/", {"text": "hi", "mode": "chat"}, format="json")
        self.client.post("/api/v1/companion/clear/")
        state = self.client.get("/api/v1/companion/").json()
        self.assertEqual(state["messages"], [])
        self.assertEqual(state["used_today"], 1)


class CompanionEnergyTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="pet_energy", password="x-Test-123")
        self.profile = get_or_create_profile(self.user)
        self.profile.reputation = 25  # level 1
        self.profile.save()
        self.client.force_authenticate(self.user)

    def _reply(self, *args, **kwargs):
        return "Javob", None

    def test_answer_spends_energy_and_empty_tank_blocks(self):
        from . import energy
        from .models import CompanionState

        with mock.patch("apps.companion.views.generate_reply", side_effect=self._reply):
            r = self.client.post("/api/v1/companion/chat/", {"text": "salom", "mode": "chat"}, format="json")
            self.assertEqual(r.status_code, 200)
            body = r.json()
            self.assertEqual(body["energy_spent"], energy.message_cost(1, "chat"))
            self.assertEqual(body["energy"], energy.capacity(1) - body["energy_spent"])

            CompanionState.objects.filter(user=self.user).update(energy=1)
            r = self.client.post("/api/v1/companion/chat/", {"text": "salom", "mode": "chat"}, format="json")
            self.assertEqual(r.status_code, 409)
            self.assertEqual(r.json()["detail"], "no_energy")

    @mock.patch("apps.companion.ai.get_active_gemini_key", return_value="")
    def test_fallback_reply_is_free(self, _key):
        from . import energy

        r = self.client.post("/api/v1/companion/chat/", {"text": "salom", "mode": "chat"}, format="json")
        self.assertEqual(r.json()["energy_spent"], 0)
        self.assertEqual(r.json()["energy"], energy.capacity(1))

    def test_recharge_is_capped_and_regen_over_time(self):
        from datetime import timedelta

        from django.utils import timezone

        from . import energy
        from .models import CompanionState

        energy.get_state(self.user, 1)
        CompanionState.objects.filter(user=self.user).update(
            energy=10, regen_at=timezone.now() - timedelta(hours=5)
        )
        self.assertEqual(energy.get_state(self.user, 1).energy, 10 + 5 * energy.REGEN_PER_HOUR[1])
        self.assertEqual(energy.recharge(self.user, 1, 500), energy.capacity(1))


class DetectLangTests(APITestCase):
    def test_detects_language(self):
        from .ai import detect_lang

        self.assertEqual(detect_lang("Привет, это мошенники?"), "ru")
        self.assertEqual(detect_lang("Salom, bu SMS firibgarlikmi? Nima qilishim kerak?"), "uz")
        self.assertEqual(detect_lang("Hello, is this message a scam?"), "en")
        self.assertEqual(detect_lang("Бу хабар қаллобликми?"), "uz")
        self.assertEqual(detect_lang("12345", default="ru"), "ru")


class CompanionStreamTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="streamer", password="x-Test-123")
        profile = get_or_create_profile(self.user)
        profile.reputation = 50
        profile.save()
        self.client.force_authenticate(self.user)

    def _collect(self, res) -> list[dict]:
        import json

        from asgiref.sync import async_to_sync

        async def read():
            return b"".join([c async for c in res.streaming_content])

        return [json.loads(line) for line in async_to_sync(read)().decode().splitlines() if line]

    def _send(self):
        return self.client.post(
            "/api/v1/companion/chat/",
            {"mode": "chat", "text": "Salom", "stream": True, "language": "uz"},
            format="json",
        )

    def test_stream_sends_pieces_then_saved_reply(self):
        with mock.patch("apps.companion.views.stream_chat_reply", return_value=iter(["Assalomu ", "alaykum!"])):
            res = self._send()
            self.assertEqual(res["Content-Type"], "application/x-ndjson; charset=utf-8")
            events = self._collect(res)
        self.assertEqual([e["text"] for e in events if e["type"] == "delta"], ["Assalomu ", "alaykum!"])
        done = events[-1]
        self.assertEqual(done["type"], "done")
        self.assertEqual(done["message"]["text"], "Assalomu alaykum!")
        self.assertGreater(done["energy_spent"], 0)
        self.assertEqual(CompanionMessage.objects.filter(user=self.user).count(), 2)

    def test_failed_stream_falls_back_for_free(self):
        def boom(**_):
            raise RuntimeError("down")
            yield  # pragma: no cover

        with mock.patch("apps.companion.views.stream_chat_reply", side_effect=boom):
            events = self._collect(self._send())
        self.assertEqual(events[-1]["type"], "done")
        self.assertEqual(events[-1]["energy_spent"], 0)

    def test_state_has_no_model_name(self):
        res = self.client.get("/api/v1/companion/")
        self.assertNotIn("model_label", res.data)
        for lvl in res.data["levels"]:
            self.assertNotIn("model", lvl)
            self.assertNotIn("model_label", lvl)
