from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient


class CactusEnterpriseBackendTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_cactus", demo=True)

    def setUp(self):
        self.client = APIClient()

    def test_full_gdd_flow_progressive_curriculum_no_xp_farming_and_once_per_day_streak(self):
        # 1. Guest Auth
        res_first_guest = self.client.post("/api/v1/auth/guest/", {"language": "uz"}, format="json")
        self.assertEqual(res_first_guest.status_code, 201)
        res = self.client.post("/api/v1/auth/guest/", {"language": "uz"}, format="json")
        self.assertEqual(res.status_code, 201)
        token = res.data["tokens"]["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        # 2. Calibration Submit
        cal_res = self.client.post(
            "/api/v1/progression/calibrate/",
            {"q1_id": "specialist", "q2_id": "strict"},
            format="json",
        )
        self.assertEqual(cal_res.status_code, 200)
        self.assertGreaterEqual(cal_res.data["user"]["stats"]["awareness"], 10)
        self.assertGreaterEqual(cal_res.data["user"]["stats"]["resilience"], 10)

        # 3. 20 Progressive Beginner-to-Pro Scenarios Sorted by Unit & Step!
        scen_res = self.client.get("/api/v1/scenarios/")
        self.assertEqual(scen_res.status_code, 200)
        scenarios = scen_res.data["scenarios"]
        self.assertEqual(len(scenarios), 20)
        self.assertEqual(scenarios[0]["slug"], "u1-sms-prize")
        self.assertEqual(scenarios[0]["unit_number"], 1)
        self.assertFalse(scenarios[0]["completed"])

        # Verify OpenAPI Swagger UI & Schema render cleanly
        self.assertEqual(self.client.get("/api/docs/").status_code, 200)
        self.assertEqual(self.client.get("/api/schema/").status_code, 200)

        first_task = scenarios[0]
        second_task = scenarios[1]

        # 4A. Solve Task 1 for the FIRST time -> Awards XP + Streak Extended Today = True!
        start_1 = self.client.post(
            "/api/v1/game/start/",
            {"template_id": first_task["id"], "language": "uz"},
            format="json",
        )
        self.assertEqual(start_1.status_code, 201)
        sid_1 = start_1.data["session"]["session_id"]

        self.client.post(
            f"/api/v1/game/{sid_1}/action/",
            {"action_type": "spot_clue", "clue_id": "c1"},
            format="json",
        )
        verdict_1 = self.client.post(
            f"/api/v1/game/{sid_1}/verdict/",
            {"verdict": "fraudster", "tactic_code": "domain_spoofing", "duration_seconds": 25},
            format="json",
        )
        self.assertEqual(verdict_1.status_code, 200)
        self.assertTrue(verdict_1.data["verdict_correct"])
        self.assertEqual(verdict_1.data["xp_earned"], 0)
        self.assertTrue(verdict_1.data["streak_extended_today"])
        self.assertFalse(verdict_1.data["is_repeat_practice"])
        xp_after_first = verdict_1.data["user"]["stats"]["total_xp"]

        # 4B. Re-play Task 1 AGAIN -> 0 XP, 0 Level/ELO inflation, is_repeat_practice = True!
        start_repeat = self.client.post(
            "/api/v1/game/start/",
            {"template_id": first_task["id"], "language": "uz"},
            format="json",
        )
        sid_repeat = start_repeat.data["session"]["session_id"]
        verdict_repeat = self.client.post(
            f"/api/v1/game/{sid_repeat}/verdict/",
            {"verdict": "fraudster", "duration_seconds": 15},
            format="json",
        )
        self.assertEqual(verdict_repeat.status_code, 200)
        self.assertEqual(verdict_repeat.data["xp_earned"], 0)
        self.assertTrue(verdict_repeat.data["is_repeat_practice"])
        self.assertFalse(verdict_repeat.data["streak_extended_today"])
        self.assertEqual(verdict_repeat.data["user"]["stats"]["total_xp"], xp_after_first)

        # 4C. Solve Task 2 on the SAME day -> Awards XP, but streak_extended_today = False!
        start_2 = self.client.post(
            "/api/v1/game/start/",
            {"template_id": second_task["id"], "language": "uz"},
            format="json",
        )
        sid_2 = start_2.data["session"]["session_id"]
        verdict_2 = self.client.post(
            f"/api/v1/game/{sid_2}/verdict/",
            {"verdict": "fraudster", "duration_seconds": 20},
            format="json",
        )
        self.assertEqual(verdict_2.status_code, 200)
        self.assertEqual(verdict_2.data["xp_earned"], 0)
        self.assertFalse(verdict_2.data["streak_extended_today"])

        # Confirm ScenarioListView now marks Task 1 & Task 2 as completed!
        scen_after = self.client.get("/api/v1/scenarios/").data["scenarios"]
        self.assertTrue(scen_after[0]["completed"])
        self.assertTrue(scen_after[1]["completed"])
        self.assertFalse(scen_after[2]["completed"])

        # 5. Voice Vishing Simulation
        v_start = self.client.post("/api/v1/voice/start/", {"language": "uz"}, format="json")
        self.assertEqual(v_start.status_code, 201)
        vid = v_start.data["voice_session_id"]
        v_expose = self.client.post(
            f"/api/v1/voice/{vid}/turn/",
            {"action": "expose_scam", "duration_seconds": 35},
            format="json",
        )
        self.assertEqual(v_expose.status_code, 200)
        self.assertTrue(v_expose.data["completed"])

        # 6. Multiplayer Tournament Arena Flow
        t_create = self.client.post("/api/v1/tournaments/create/", {"language": "uz"}, format="json")
        self.assertEqual(t_create.status_code, 201)
        code = t_create.data["lobby"]["code"]
        t_start = self.client.post(f"/api/v1/tournaments/{code}/start/", {}, format="json")
        self.assertEqual(t_start.status_code, 200)

        # 7. Security: AI server config endpoint is strictly locked to staff/superusers
        self.assertEqual(self.client.get("/api/v1/auth/ai-config/").status_code, 403)
        self.assertEqual(
            self.client.post("/api/v1/auth/ai-config/", {"gemini_api_key": "x"}, format="json").status_code,
            403,
        )


class GddP0IntegrityTests(TestCase):
    """P0 fixes: Resilience/Awareness growth integrity, server-side duration, Hall of Fame split."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_cactus", demo=True)

    def setUp(self):
        self.client = APIClient()
        res = self.client.post("/api/v1/auth/guest/", {"language": "en"}, format="json")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['tokens']['access']}")
        self.scenarios = self.client.get("/api/v1/scenarios/").data["scenarios"]

    def _fraud_template(self):
        from apps.scenarios.models import ScenarioTemplate

        return ScenarioTemplate.objects.filter(
            is_active=True, is_real_character=False, min_reputation_required=0, uses_urgency=True
        ).first()

    def test_resistance_pattern_matches_whole_words_only(self):
        from apps.gameplay.views import _is_resistance_reply

        self.assertTrue(_is_resistance_reply("I will verify this with the helpdesk"))
        self.assertTrue(_is_resistance_reply("Kodni bermayman"))
        self.assertTrue(_is_resistance_reply("Перезвоню по официальному номеру"))
        self.assertFalse(_is_resistance_reply("Please provide the video"))
        self.assertFalse(_is_resistance_reply("I know, okay"))

    def test_correct_verdict_without_resisting_gives_no_resilience(self):
        tpl = self._fraud_template()
        sid = self.client.post(
            "/api/v1/game/start/", {"template_id": str(tpl.id), "language": "en"}, format="json"
        ).data["session"]["session_id"]
        res = self.client.post(
            f"/api/v1/game/{sid}/verdict/",
            {"verdict": "fraudster", "tactic_code": tpl.primary_tactic_code, "duration_seconds": 5},
            format="json",
        )
        self.assertTrue(res.data["verdict_correct"])
        stats = {c["stat"] for c in res.data["stat_contributions"]}
        self.assertNotIn("resilience", stats)

    def test_repeated_verdict_returns_the_same_result(self):
        """A phone that lost the answer on a weak network resends the verdict."""
        tpl = self._fraud_template()
        sid = self.client.post(
            "/api/v1/game/start/", {"template_id": str(tpl.id), "language": "en"}, format="json"
        ).data["session"]["session_id"]
        body = {"verdict": "fraudster", "tactic_code": tpl.primary_tactic_code, "duration_seconds": 5}
        first = self.client.post(f"/api/v1/game/{sid}/verdict/", body, format="json")
        again = self.client.post(f"/api/v1/game/{sid}/verdict/", body, format="json")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(again.status_code, 200)
        self.assertEqual(again.data["xp_earned"], first.data["xp_earned"])
        self.assertEqual(again.data["verdict_correct"], first.data["verdict_correct"])

    def test_tool_revealed_clue_does_not_grow_awareness(self):
        tpl = self._fraud_template()
        loc = tpl.translations.get("en", {})
        tool = next((t for t in loc.get("verification_tools", []) if t.get("reveals_clue_id")), None)
        if not tool:
            self.skipTest("seed template has no clue-revealing tool")
        sid = self.client.post(
            "/api/v1/game/start/", {"template_id": str(tpl.id), "language": "en"}, format="json"
        ).data["session"]["session_id"]
        self.client.post(
            f"/api/v1/game/{sid}/action/",
            {"action_type": "tool", "tool_code": tool["code"], "language": "en"},
            format="json",
        )
        res = self.client.post(
            f"/api/v1/game/{sid}/verdict/",
            {"verdict": "fraudster", "tactic_code": tpl.primary_tactic_code},
            format="json",
        )
        stats = {c["stat"] for c in res.data["stat_contributions"]}
        self.assertNotIn("awareness", stats)

    def test_client_duration_is_ignored(self):
        from apps.gameplay.models import GameSession

        tpl = self._fraud_template()
        sid = self.client.post(
            "/api/v1/game/start/", {"template_id": str(tpl.id), "language": "en"}, format="json"
        ).data["session"]["session_id"]
        self.client.post(
            f"/api/v1/game/{sid}/verdict/",
            {"verdict": "fraudster", "duration_seconds": 99999},
            format="json",
        )
        self.assertLess(GameSession.objects.get(id=sid).duration_seconds, 60)

    def test_untouchable_synergy_does_not_grant_mythic_hall_of_fame(self):
        from apps.accounts.models import User
        from apps.progression.engine import evaluate_and_award_achievements, get_or_create_profile
        from apps.progression.models import UserAchievement

        user = User.objects.filter(is_guest=True).order_by("-date_joined").first()
        profile = get_or_create_profile(user)
        profile.awareness = profile.intuition = profile.speed = profile.resilience = 50
        profile.reputation = 60
        profile.save()

        evaluate_and_award_achievements(profile)
        evaluate_and_award_achievements(profile)
        profile.refresh_from_db()

        self.assertIsNotNone(profile.untouchable_date)
        self.assertFalse(profile.hall_of_fame_unlocked)
        self.assertFalse(
            UserAchievement.objects.filter(user=user, achievement__code="hall_of_fame").exists()
        )
        hof = self.client.get("/api/v1/progression/leaderboards/").data["hall_of_fame"]
        mine = [r for r in hof if r["is_me"]]
        self.assertEqual(mine[0]["induction_reason"], "the_untouchable")


class GddP1SeasonsBoardsNotificationsTests(TestCase):
    """P1: seasonal boss + Serial Slayer, Newcomer-free boards, filtered feed, teammate notifications."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_cactus", demo=True)

    def _guest(self):
        client = APIClient()
        res = client.post("/api/v1/auth/guest/", {"language": "en"}, format="json")
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['tokens']['access']}")
        from apps.accounts.models import User

        return client, User.objects.get(username=res.data["user"]["username"])

    def test_curriculum_has_no_boss_and_seasonal_boss_is_rep_gated(self):
        client, _ = self._guest()
        data = client.get("/api/v1/scenarios/").data
        self.assertEqual(len(data["scenarios"]), 20)
        self.assertFalse(any(s["is_boss_scenario"] for s in data["scenarios"]))
        # Every curriculum card carries its own unit; the boss card has none (never lands in Unit 1)
        self.assertTrue(all(isinstance(s["unit_number"], int) for s in data["scenarios"]))
        self.assertIsNone(data["seasonal_boss"]["unit_number"])
        boss = data["seasonal_boss"]
        self.assertIsNotNone(boss)
        self.assertTrue(boss["season_active"])
        self.assertEqual(boss["min_reputation_required"], 80)
        self.assertTrue(boss["locked_by_reputation"])
        res = client.post("/api/v1/game/start/", {"template_id": boss["id"]}, format="json")
        self.assertEqual(res.status_code, 403)

    def test_boss_outside_its_season_is_blocked(self):
        from datetime import timedelta
        from django.utils import timezone
        from apps.progression.engine import get_or_create_profile
        from apps.scenarios.models import Season

        client, user = self._guest()
        prof = get_or_create_profile(user)
        prof.reputation = 90
        prof.reputation_updated_at = timezone.now()
        prof.save()
        boss_id = client.get("/api/v1/scenarios/").data["seasonal_boss"]["id"]
        Season.objects.filter(number=1).update(ends_on=timezone.localdate() - timedelta(days=1))
        res = client.post("/api/v1/game/start/", {"template_id": boss_id}, format="json")
        self.assertEqual(res.status_code, 403)
        self.assertIsNone(client.get("/api/v1/scenarios/").data["seasonal_boss"])

    def test_serial_slayer_needs_three_consecutive_seasons(self):
        from datetime import timedelta
        from django.utils import timezone
        from apps.progression.engine import get_or_create_profile
        from apps.scenarios.models import ScenarioTemplate, Season

        client, user = self._guest()
        prof = get_or_create_profile(user)
        prof.reputation = 90
        prof.reputation_updated_at = timezone.now()
        prof.save()
        boss1 = ScenarioTemplate.objects.get(slug="boss-operation-chimera")
        today = timezone.localdate()

        def win(tpl):
            # Keep the player at Rep 90 (past placement, so no forced reputation recalculation)
            type(prof).objects.filter(pk=prof.pk).update(
                reputation=90, total_games=10, placement_games_played=5,
                reputation_updated_at=timezone.now(),
            )
            sid = client.post("/api/v1/game/start/", {"template_id": str(tpl.id)}, format="json").data[
                "session"
            ]["session_id"]
            client.post(
                f"/api/v1/game/{sid}/verdict/",
                {"verdict": "fraudster", "tactic_code": tpl.primary_tactic_code},
                format="json",
            )

        win(boss1)
        for n in (2, 3):
            # The previous season ends, the next one starts today with its own boss
            Season.objects.filter(number=n - 1).update(ends_on=today - timedelta(days=1))
            season = Season.objects.create(number=n, name=f"S{n}", starts_on=today, ends_on=today + timedelta(days=60))
            tpl = ScenarioTemplate.objects.get(pk=boss1.pk)
            tpl.pk = None
            tpl.id = None
            tpl.slug = f"boss-s{n}"
            tpl.season = season
            tpl.save()
            win(tpl)

        user.refresh_from_db()
        prof.refresh_from_db()
        self.assertEqual(prof.consecutive_boss_wins, 3)
        self.assertTrue(user.has_serial_slayer_title)

    def test_newcomers_hidden_from_other_players_boards(self):
        from apps.progression.engine import get_or_create_profile

        viewer, _ = self._guest()
        _, newcomer = self._guest()
        prof = get_or_create_profile(newcomer)
        prof.reputation = 15
        prof.save()
        boards = viewer.get("/api/v1/progression/leaderboards/").data
        self.assertIn("monthly", boards)
        for key in ("weekly", "monthly", "all_time"):
            names = {r["user_id"] for r in boards[key]}
            self.assertNotIn(str(newcomer.id), names, key)

    def test_teammate_notifications_and_org_scoped_feed(self):
        from apps.accounts.models import Organization
        from apps.progression.models import CityActivity

        alice_client, alice = self._guest()
        bob_client, bob = self._guest()
        shared_org = Organization.objects.first()
        alice.organization = shared_org
        alice.save(update_fields=["organization"])
        bob.organization = shared_org
        bob.save(update_fields=["organization"])
        other_org = Organization.objects.exclude(id=shared_org.id).first()
        alice_client.post("/api/v1/progression/notifications/")  # seed events already read
        bob_client.post("/api/v1/progression/notifications/")
        CityActivity.objects.create(
            user=bob, organization=bob.organization, event_type="achievement",
            headline_en="Bob unlocked First Blood!", headline_ru="x", headline_uz="x",
            metadata={"achievement_code": "first_blood", "rarity": "common"},
        )
        if other_org:
            CityActivity.objects.create(
                user=bob, organization=other_org, event_type="achievement",
                headline_en="Other org event", headline_ru="x", headline_uz="x",
            )

        notes = alice_client.get("/api/v1/progression/notifications/?lang=en").data
        self.assertEqual(notes["unread_count"], 1)
        self.assertIn("Bob unlocked", notes["notifications"][0]["headline"])
        # Own achievements are never "teammate" notifications
        self.assertEqual(bob_client.get("/api/v1/progression/notifications/").data["unread_count"], 0)
        alice_client.post("/api/v1/progression/notifications/")
        self.assertEqual(alice_client.get("/api/v1/progression/notifications/").data["unread_count"], 0)

        feed = alice_client.get("/api/v1/progression/city-feed/?lang=en").data["events"]
        self.assertFalse(any(e["headline"] == "Other org event" for e in feed))


class ProductionSeedTests(TestCase):
    def test_seed_without_demo_creates_content_but_no_accounts(self):
        import os
        from unittest import mock

        from apps.accounts.models import Organization, User
        from apps.progression.models import Achievement
        from apps.scenarios.models import ScenarioTemplate, Season

        with mock.patch.dict(os.environ, {"DJANGO_SUPERUSER_USERNAME": "", "DJANGO_SUPERUSER_PASSWORD": ""}):
            call_command("seed_cactus")
        self.assertEqual(User.objects.count(), 0)
        self.assertEqual(Organization.objects.count(), 0)
        self.assertEqual(Achievement.objects.count(), 11)
        self.assertEqual(ScenarioTemplate.objects.filter(is_active=True, is_boss_scenario=False).count(), 20)
        self.assertTrue(Season.objects.filter(number=1).exists())

    def test_superuser_comes_from_environment(self):
        import os
        from unittest import mock

        from apps.accounts.models import User

        env = {"DJANGO_SUPERUSER_USERNAME": "hr-root", "DJANGO_SUPERUSER_PASSWORD": "s3cret-Pass-123"}
        with mock.patch.dict(os.environ, env):
            call_command("seed_cactus")
        admin = User.objects.get(username="hr-root")
        self.assertTrue(admin.is_superuser and admin.is_staff)
        self.assertTrue(admin.check_password("s3cret-Pass-123"))
        self.assertFalse(User.objects.filter(username="admin").exists())


class GddGameRulesTests(TestCase):
    """Deep-dive audit fixes: content gates, Iron Mind, adaptive picker + fraudster behaviour,
    consistency factor, streak rule, Trollmaster counting, Hall of Fame difficulty decile."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_cactus", demo=True)

    def _guest(self, reputation=None):
        from django.utils import timezone
        from apps.accounts.models import User
        from apps.progression.engine import get_or_create_profile

        client = APIClient()
        res = client.post("/api/v1/auth/guest/", {"language": "en"}, format="json")
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['tokens']['access']}")
        user = User.objects.get(username=res.data["user"]["username"])
        profile = get_or_create_profile(user)
        if reputation is not None:
            type(profile).objects.filter(pk=profile.pk).update(
                reputation=reputation, total_games=10, placement_games_played=5,
                reputation_updated_at=timezone.now(),
            )
            profile.refresh_from_db()
        return client, user, profile

    # 1. Content gates
    def test_regular_cases_are_open_and_only_the_boss_is_gated(self):
        from apps.scenarios.models import ScenarioTemplate

        expert = ScenarioTemplate.objects.get(slug="u5-legit-escrow-audit")
        expert.min_reputation_required = 50  # a stale value from an old seed does not lock it
        self.assertEqual(expert.required_reputation, 0)
        boss = ScenarioTemplate.objects.filter(is_boss_scenario=True).first()
        self.assertGreaterEqual(boss.required_reputation, 80)

        client, _, _ = self._guest(reputation=5)
        cards = client.get("/api/v1/scenarios/").data["scenarios"]
        self.assertFalse(any(c["locked_by_reputation"] for c in cards if not c["is_boss_scenario"]))
        res = client.post("/api/v1/game/start/", {"template_id": str(expert.id)}, format="json")
        self.assertEqual(res.status_code, 201)

    # 2. Iron Mind
    def test_iron_mind_reduces_pressure_drain_by_40_percent(self):
        from apps.gameplay.views import pressure_drain_per_spike
        from apps.progression.engine import get_unlocked_perks

        _, _, profile = self._guest()
        self.assertEqual(pressure_drain_per_spike(get_unlocked_perks(profile)), 8.0)
        profile.resilience = 50
        self.assertEqual(pressure_drain_per_spike(get_unlocked_perks(profile)), 4.8)

    def test_pressure_timeout_blocks_speed_and_resilience(self):
        from datetime import timedelta
        from apps.gameplay.models import GameSession
        from apps.scenarios.models import ScenarioTemplate

        client, _, _ = self._guest()
        tpl = ScenarioTemplate.objects.filter(
            is_active=True, channel="transaction", is_real_character=False, time_limit_seconds__gt=0,
            min_reputation_required=0,
        ).exclude(difficulty__in=("expert", "boss")).first()
        if not tpl:
            self.skipTest("no timed wire scenario in seed")
        state = client.post("/api/v1/game/start/", {"template_id": str(tpl.id)}, format="json").data["session"]
        self.assertTrue(state["pressure_timer_enabled"])
        self.assertGreater(state["pressure_drain_seconds_total"], 0)  # opening line is a pressure spike
        sid = state["session_id"]
        GameSession.objects.filter(id=sid).update(
            started_at=GameSession.objects.get(id=sid).started_at - timedelta(seconds=tpl.time_limit_seconds + 60)
        )
        res = client.post(
            f"/api/v1/game/{sid}/verdict/",
            {"verdict": "fraudster", "tactic_code": tpl.primary_tactic_code},
            format="json",
        )
        self.assertTrue(res.data["pressure_timed_out"])
        stats = {c["stat"] for c in res.data["stat_contributions"]}
        self.assertFalse({"speed", "resilience"} & stats)

    # 3. Adaptive picker + fraudster behaviour
    def test_city_legend_gets_only_high_difficulty_cases(self):
        from apps.gameplay.views import reputation_difficulty_band

        self.assertEqual(reputation_difficulty_band(10), ("easy", "medium"))
        self.assertEqual(reputation_difficulty_band(80), ("hard", "expert", "boss"))
        client, _, _ = self._guest(reputation=80)
        for _ in range(3):
            diff = client.post("/api/v1/game/start/", {}, format="json").data["session"]["difficulty"]
            self.assertIn(diff, ("hard", "expert", "boss"))

    def test_low_reputation_fraudster_gives_up_and_line_closes(self):
        from unittest import mock
        from django.test import override_settings
        from apps.scenarios.models import ScenarioTemplate

        client, _, _ = self._guest(reputation=15)
        tpl = ScenarioTemplate.objects.filter(
            is_active=True, is_real_character=False, min_reputation_required=0
        ).exclude(difficulty__in=("expert", "boss")).first()
        sid = client.post("/api/v1/game/start/", {"template_id": str(tpl.id)}, format="json").data["session"][
            "session_id"
        ]
        gave_up = False
        with mock.patch("apps.gameplay.ai_orchestrator.get_active_gemini_key", return_value=""), override_settings(
            OPENROUTER_API_KEY=""
        ):
            for _ in range(14):
                res = client.post(
                    f"/api/v1/game/{sid}/action/",
                    {"action_type": "text", "input_text": "No. I will verify this with the official helpdesk."},
                    format="json",
                )
                if res.data["extra"].get("counterparty_gave_up"):
                    gave_up = True
                    break
            self.assertTrue(gave_up)
            closed = client.post(
                f"/api/v1/game/{sid}/action/", {"action_type": "text", "input_text": "Hello?"}, format="json"
            )
        self.assertEqual(closed.data["session"]["turns"][-1]["action_type"], "ended")

    # 4. Consistency: last 30 days vs lifetime
    def test_consistency_rewards_recent_improvement_over_decline(self):
        from datetime import timedelta
        from django.utils import timezone
        from apps.gameplay.models import GameSession
        from apps.progression.engine import recalculate_reputation
        from apps.scenarios.models import ScenarioTemplate

        tpl = ScenarioTemplate.objects.filter(is_active=True).first()
        now = timezone.now()

        def player(old_correct, recent_correct):
            _, user, profile = self._guest()
            for i, ok in enumerate(old_correct):
                GameSession.objects.create(user=user, template=tpl, status="completed", verdict_correct=ok,
                                           completed_at=now - timedelta(days=60 + i))
            for i, ok in enumerate(recent_correct):
                GameSession.objects.create(user=user, template=tpl, status="completed", verdict_correct=ok,
                                           completed_at=now - timedelta(days=1 + i))
            total = len(old_correct) + len(recent_correct)
            profile.total_games = total
            profile.correct_verdicts = sum(old_correct) + sum(recent_correct)
            profile.accuracy_pct = round(profile.correct_verdicts / total * 100, 2)
            profile.save()
            recalculate_reputation(profile, force=True)
            return profile.reputation_factors["consistency_20"]

        improving = player([False] * 6, [True] * 6)
        declining = player([True] * 6, [False] * 6)
        self.assertGreater(improving, declining)

    # 5. Streak
    def test_wrong_verdict_still_extends_streak_and_stale_streak_shows_zero(self):
        from datetime import timedelta
        from django.utils import timezone
        from apps.accounts.serializers import live_streak
        from apps.scenarios.models import ScenarioTemplate

        client, _, profile = self._guest()
        tpl = ScenarioTemplate.objects.filter(is_active=True, is_real_character=False, min_reputation_required=0).first()
        sid = client.post("/api/v1/game/start/", {"template_id": str(tpl.id)}, format="json").data["session"][
            "session_id"
        ]
        res = client.post(f"/api/v1/game/{sid}/verdict/", {"verdict": "real_employee"}, format="json")
        self.assertFalse(res.data["verdict_correct"])
        self.assertTrue(res.data["streak_extended_today"])

        profile.refresh_from_db()
        profile.last_played_date = timezone.localdate() - timedelta(days=3)
        profile.current_streak = 6
        self.assertEqual(live_streak(profile), 0)

    # 6. Trollmaster
    def test_trollmaster_counts_only_fraudster_messages(self):
        from apps.gameplay.models import GameSession, SessionTurn
        from apps.gameplay.views import count_fraudster_messages
        from apps.scenarios.models import ScenarioTemplate

        _, user, _ = self._guest()
        session = GameSession.objects.create(user=user, template=ScenarioTemplate.objects.first())
        kinds = ["system"] + ["text"] * 5 + ["tool"] * 4 + ["ended"] * 3
        for n, kind in enumerate(kinds, start=1):
            SessionTurn.objects.create(session=session, turn_number=n, action_type=kind,
                                       player_input="x", counterparty_reply="y")
        self.assertEqual(count_fraudster_messages(session), 6)

    # 7. Hall of Fame difficulty decile
    def test_hall_of_fame_requires_top_10_percent_difficulty(self):
        from apps.gameplay.models import GameSession
        from apps.progression.engine import _in_top_difficulty_decile
        from apps.scenarios.models import ScenarioTemplate

        tpl = ScenarioTemplate.objects.first()
        users = []
        for elo in range(800, 1800, 100):  # 10 players
            _, user, _ = self._guest()
            GameSession.objects.create(user=user, template=tpl, status="completed", scenario_elo=elo)
            users.append(user)
        self.assertTrue(_in_top_difficulty_decile(users[-1].id, 1700))
        self.assertFalse(_in_top_difficulty_decile(users[0].id, 1500))


class PlayStoreComplianceTests(TestCase):
    """Google Play: public privacy policy + in-app and web account deletion."""

    def _registered(self):
        client = APIClient()
        res = client.post(
            "/api/v1/auth/register/",
            {"username": "delme", "email": "delme@example.com", "password": "Str0ng-pass!", "language": "en"},
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['tokens']['access']}")
        return client

    def test_privacy_and_delete_pages_are_public(self):
        from django.conf import settings

        anon = APIClient()
        for lang in ("uz", "ru", "en"):
            res = anon.get(f"/privacy/?lang={lang}")
            self.assertEqual(res.status_code, 200)
            self.assertContains(res, settings.SUPPORT_EMAIL)
            self.assertEqual(anon.get(f"/account/delete/?lang={lang}").status_code, 200)

    def test_in_app_deletion_requires_password_and_removes_everything(self):
        from apps.accounts.models import User
        from apps.progression.models import PlayerProfile

        client = self._registered()
        self.assertEqual(client.delete("/api/v1/auth/me/", {"password": "wrong"}, format="json").status_code, 400)
        res = client.delete("/api/v1/auth/me/", {"password": "Str0ng-pass!"}, format="json")
        self.assertEqual(res.status_code, 204)
        self.assertFalse(User.objects.filter(username="delme").exists())
        self.assertFalse(PlayerProfile.objects.filter(user__username="delme").exists())

    def test_guest_can_delete_without_password(self):
        client = APIClient()
        res = client.post("/api/v1/auth/guest/", {"language": "uz"}, format="json")
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['tokens']['access']}")
        self.assertEqual(client.delete("/api/v1/auth/me/").status_code, 204)

    def test_web_deletion_form(self):
        from django.test import Client
        from apps.accounts.models import User

        self._registered()
        web = Client(enforce_csrf_checks=False)
        bad = web.post("/account/delete/", {"identifier": "delme", "password": "nope"})
        self.assertEqual(bad.status_code, 400)
        ok = web.post("/account/delete/?lang=en", {"identifier": "delme@example.com", "password": "Str0ng-pass!"})
        self.assertEqual(ok.status_code, 200)
        self.assertContains(ok, "has been deleted")
        self.assertFalse(User.objects.filter(username="delme").exists())


class ArenaVarietyTests(TestCase):
    def test_mafia_cases_and_alibis_localize_cleanly(self):
        from apps.tournaments import arena_content

        codes = {arena_content.pick_case()["code"] for _ in range(30)}
        self.assertGreaterEqual(len(codes), 2)

        case = arena_content.pick_case("swift_heist")
        innocent = arena_content.build_alibi_for_participant(case, 0, False, "uz")
        fraud = arena_content.build_alibi_for_participant(case, 0, True, "uz")
        self.assertNotEqual(innocent, fraud)

        reply = arena_content.cross_examine_reply(
            target_name="Sardor", is_fraudster=True, other_name="Nilufar", lang="ru"
        )
        self.assertNotIn("{other}", reply)
        ru_lines = {e["ru"].format(other="Nilufar") for e in arena_content.FRAUDSTER_REPLIES}
        self.assertIn(reply, ru_lines)

    def test_system_lines_follow_language(self):
        from apps.tournaments.arena_content import system_line

        self.assertIn("Стол", system_line("room_created", "ru", code="CCT-1"))
        self.assertIn("Stol", system_line("room_created", "uz", code="CCT-1"))


class ProfileAvatarTests(TestCase):
    """Preset profile pictures: random on sign-up, changeable later via PATCH /auth/me/."""

    def test_register_assigns_random_preset_and_patch_validates(self):
        client = APIClient()
        res = client.post(
            "/api/v1/auth/register/",
            {"username": "avatar_user", "email": "avatar@example.com", "password": "Sup3rSecret!"},
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        self.assertRegex(res.data["user"]["avatar_seed"], r"^avatar-(0[1-9]|1[0-2])$")
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['tokens']['access']}")

        ok = client.patch("/api/v1/auth/me/", {"avatar_seed": "avatar-07"}, format="json")
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.data["user"]["avatar_seed"], "avatar-07")

        for bad in ("avatar-13", "avatar-00", "cactus-01", "../x"):
            res_bad = client.patch("/api/v1/auth/me/", {"avatar_seed": bad}, format="json")
            self.assertEqual(res_bad.status_code, 400)

    def test_guest_gets_preset_avatar(self):
        res = APIClient().post("/api/v1/auth/guest/", {"language": "uz"}, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertRegex(res.data["user"]["avatar_seed"], r"^avatar-\d{2}$")


class AchievementProgressTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_cactus")

    def test_cabinet_reports_own_progress(self):
        from django.contrib.auth import get_user_model
        from rest_framework.test import APIClient

        from apps.progression.engine import get_or_create_profile

        user = get_user_model().objects.create_user(username="trophy_hunter", password="x-Test-123")
        profile = get_or_create_profile(user)
        profile.best_streak = 3
        profile.urgency_wins_count = 50
        profile.save()
        client = APIClient()
        client.force_authenticate(user)
        items = {a["code"]: a for a in client.get("/api/v1/progression/achievements/").data["achievements"]}
        self.assertEqual((items["seven_days_standing"]["progress_current"], items["seven_days_standing"]["progress_target"]), (3, 7))
        self.assertEqual(items["pressure_cooker"]["progress_current"], 20)

    def test_share_is_real_and_zero_when_nobody_has_it(self):
        from django.contrib.auth import get_user_model
        from rest_framework.test import APIClient

        from apps.progression.engine import get_or_create_profile
        from apps.progression.models import Achievement, UserAchievement

        User = get_user_model()
        players = []
        for i in range(4):
            u = User.objects.create_user(username=f"player_{i}", password="x-Test-123")
            p = get_or_create_profile(u)
            p.total_games = 3
            p.save()
            players.append(u)
        client = APIClient()
        client.force_authenticate(players[0])
        items = client.get("/api/v1/progression/achievements/").data["achievements"]
        for a in items:
            self.assertEqual((a["global_pct"], a["earners_count"]), (0.0, 0), a["code"])

        ach = Achievement.objects.first()
        UserAchievement.objects.create(user=players[1], achievement=ach)
        items = {a["code"]: a for a in client.get("/api/v1/progression/achievements/").data["achievements"]}
        self.assertEqual(items[ach.code]["earners_count"], 1)
        self.assertEqual(items[ach.code]["global_pct"], 25.0)
