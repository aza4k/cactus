import re
from datetime import timedelta
from django.core.cache import cache
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.serializers import serialize_full_user
from apps.progression.engine import (
    calculate_elo_delta,
    compute_level_info,
    evaluate_and_award_achievements,
    get_or_create_profile,
    get_synergies,
    get_unlocked_perks,
    recalculate_reputation,
)
from apps.progression.models import CityActivity, StatContributionLog
from apps.scenarios.models import DailyChallenge, DailyCompletion, ScenarioTemplate
from apps.scenarios.counterparty_i18n import counterparty_for
from apps.voice_sim.tts_service import spoken_text, tts_audio_url
from .ai_orchestrator import generate_counterparty_turn, scripted_call_turn
from .models import GameSession, SessionTurn

ALL_TACTIC_OPTIONS = [
    {
        "code": "urgency_authority",
        "en": "Executive Authority + Artificial Urgency",
        "ru": "Давление авторитетом + искусственная срочность",
        "uz": "Rahbariyat avtoriteti va sun'iy shoshiltirish bosimi",
    },
    {
        "code": "domain_spoofing",
        "en": "Corporate Domain Spoofing & Credential Harvesting",
        "ru": "Подмена корпоративного домена и кража учетных данных",
        "uz": "Korporativ domenni soxtalashtirish va parol o'g'irlash",
    },
    {
        "code": "reverse_payout_trap",
        "en": "Reverse Payout / CVV & OTP Extraction Trap",
        "ru": "Ловушка возврата средств (выманивание CVV и SMS-кода)",
        "uz": "Teskari to'lov tuzog'i (CVV va SMS-kodni olish)",
    },
    {
        "code": "forged_mandate_malware",
        "en": "Forged Regulatory Mandate & Malware Payload",
        "ru": "Поддельное предписание регулятора и вредоносный файл",
        "uz": "Soxta rasmiy talabnoma va zararli dastur (.exe) tuzog'i",
    },
    {
        "code": "legitimate_protocol",
        "en": "None — Verified Standard Corporate Protocol",
        "ru": "Манипуляций нет — штатный корпоративный регламент",
        "uz": "Manipulyatsiya yo'q — tasdiqlangan rasmiy tartib",
    },
]

# Resilience: verification / refusal intent, matched on whole words (stems allowed) so that
# ordinary words like "provide", "know" or "video" no longer count as resisting pressure.
RESISTANCE_PATTERN = re.compile(
    r"\b("
    r"verif\w*|check\w*|official\w*|refus\w*|decline\w*|no|not|never|ticket\w*|id|badge|supervisor|helpdesk|call\s*back"
    r"|tekshir\w*|rasmiy\w*|rad\s+et\w*|yo'q|bermayman|bermay\w*|tiket\w*|rahbar\w*|qayta\s+ter\w*"
    r"|провер\w*|официальн\w*|отказ\w*|нет|не\s+буду|не\s+скажу|перезвон\w*|тикет\w*|руководител\w*"
    r")\b",
    re.IGNORECASE | re.UNICODE,
)


# Manipulation pressure: every fraudster pressure spike drains the pressure countdown.
# Iron Mind (Resilience 50) makes every manipulation tactic 40% less effective.
PRESSURE_DRAIN_SECONDS = 8.0


def has_pressure_timer(template) -> bool:
    """Phone, wire and boss cases run against a pressure countdown (same rule as the app)."""
    return template.time_limit_seconds > 0 and (
        template.channel in ("phone_call", "transaction") or template.is_boss_scenario
    )


def pressure_drain_per_spike(perks: dict) -> float:
    return round(PRESSURE_DRAIN_SECONDS * (1 - perks["manipulation_reduction_pct"] / 100.0), 2)


LOW_REP_GIVE_UP_AFTER_MESSAGES = 10
LOW_REP_GIVE_UP_AFTER_RESISTANCE = 3

FRAUDSTER_GIVE_UP_TEXT = {
    "uz": "Mayli, bo'ldi... Siz bilan gaplashib bo'lmaydi. (qo'ng'iroq uzildi)",
    "ru": "Ладно, всё... С вами бесполезно разговаривать. (собеседник отключился)",
    "en": "Fine, forget it... You're impossible to talk to. (the caller hung up)",
}
LINE_CLOSED_TEXT = {
    "uz": "(Aloqa uzilgan — suhbatdosh javob bermayapti. Hukmingizni chiqaring.)",
    "ru": "(Связь прервана — собеседник не отвечает. Вынесите вердикт.)",
    "en": "(The line is closed — nobody is answering. Submit your verdict.)",
}


def count_fraudster_messages(session) -> int:
    """Messages the counterparty actually sent (opening + replies; not tool results or a closed line)."""
    return session.turns.exclude(action_type__in=("tool", "ended")).count()


def fraudster_gives_up(reputation: int, fraudster_messages: int, resisted: int) -> bool:
    return (
        reputation <= 40
        and fraudster_messages >= LOW_REP_GIVE_UP_AFTER_MESSAGES
        and resisted >= LOW_REP_GIVE_UP_AFTER_RESISTANCE
    )


def extend_daily_streak(profile, today) -> bool:
    """Extends the daily streak on the first completed scenario of a calendar day."""
    if profile.last_played_date == today:
        return False
    if profile.last_played_date == today - timedelta(days=1):
        profile.current_streak += 1
    else:
        profile.current_streak = 1
    profile.last_played_date = today
    profile.had_mistake_today = False
    profile.best_streak = max(profile.best_streak, profile.current_streak)
    return True


def update_perfect_days(profile, template, verdict_correct: bool, today) -> None:
    """Unbreakable: a day counts when the player solved a Medium+ case with no wrong verdict that
    day. Replays count too: with 20 cases, fresh ones alone could never fill 30 days."""
    if not verdict_correct:
        profile.had_mistake_today = True
        profile.consecutive_perfect_days = 0
    elif template.difficulty != "easy" and not profile.had_mistake_today and profile.last_perfect_date != today:
        if profile.last_perfect_date == today - timedelta(days=1):
            profile.consecutive_perfect_days += 1
        else:
            profile.consecutive_perfect_days = 1
        profile.last_perfect_date = today


def reputation_difficulty_band(reputation: int) -> tuple[str, ...]:
    """Difficulties served by the adaptive picker for each GDD reputation tier."""
    if reputation <= 20:  # Newcomer: basic, unsophisticated attacks
        return ("easy", "medium")
    if reputation <= 40:  # Cautious Resident
        return ("easy", "medium", "hard")
    if reputation <= 70:  # District Detective: upgraded tactics
        return ("medium", "hard", "expert")
    if reputation <= 90:  # City Legend: only high-difficulty scenarios
        return ("hard", "expert", "boss")
    return ("expert", "boss")  # Untouchable: the most sophisticated cases


def _is_resistance_reply(text: str) -> bool:
    return bool(RESISTANCE_PATTERN.search(text or ""))


def _serialize_session_state(session: GameSession, profile, lang: str = "ru") -> dict:
    template = session.template
    loc = template.translations.get(lang) or template.translations.get("en", {})
    perks = get_unlocked_perks(profile, lang=lang)
    synergies = get_synergies(profile, lang=lang)
    syn_codes = {s["code"] for s in synergies if s["unlocked"]}
    active_perks = set(perks["active_codes"])

    clues_raw = loc.get("clues", [])
    # Before completion, expose hotspot zones/IDs for UI interaction without spoiling unfound text unless spotted
    visible_clues = []
    for c in clues_raw:
        cid = c["id"]
        spotted = cid in (session.clues_spotted or [])
        visible_clues.append(
            {
                "id": cid,
                "zone": c.get("zone", "body"),
                "subtle": bool(c.get("subtle", False)),
                "spotted": spotted,
                "text": c["text"] if spotted or session.status == "completed" else "",
                # Awareness Lv.10: subtle pulse on inspectable hotspots!
                "pulse_hint": "subtle_pulse" in active_perks and not spotted,
            }
        )

    # Verdict tactic options (+ Intuition Lv.35 eliminates 1 wrong distractor on Medium/Hard!)
    eliminated_code = None
    if "verdict_eliminator" in active_perks and template.difficulty in ("medium", "hard", "expert", "boss"):
        correct_code = "legitimate_protocol" if template.is_real_character else template.primary_tactic_code
        distractors = [t["code"] for t in ALL_TACTIC_OPTIONS if t["code"] != correct_code and t["code"] != "legitimate_protocol"]
        if distractors:
            eliminated_code = distractors[0]

    tactic_choices = [
        {
            "code": t["code"],
            "label": t.get(lang, t["en"]),
            "eliminated_by_intuition": t["code"] == eliminated_code,
        }
        for t in ALL_TACTIC_OPTIONS
    ]

    stages = loc.get("stages", [])
    curr_stage = stages[min(session.stage_index, len(stages) - 1)] if stages else {}
    if template.channel == ScenarioTemplate.Channel.PHONE_CALL and session.stage_index >= len(stages):
        curr_stage = {}  # the scripted call is over: nothing left to say

    turns_serialized = [
        {
            "turn_number": tr.turn_number,
            "action_type": tr.action_type,
            "player_input": tr.player_input,
            "counterparty_reply": tr.counterparty_reply,
            "revealed_clue_id": tr.revealed_clue_id,
            "pressure_spike": tr.pressure_spike,
            "timestamp": tr.created_at.strftime("%H:%M"),
        }
        for tr in session.turns.all()
    ]

    # Pressure Proof synergy (Speed 30 + Resilience 30): under deadline attacks the timer slows
    # at least like Speed Lv.10 and pressure tactics are highlighted.
    pressure_proof = "pressure_proof" in syn_codes and template.uses_urgency
    timer_multiplier = perks["timer_speed_multiplier"]
    if pressure_proof:
        timer_multiplier = min(timer_multiplier, round(1 / 1.15, 4))
    effective_time_limit = (
        0
        if session.is_replay_practice
        else round(template.time_limit_seconds / timer_multiplier)
    )
    pressure_timer_enabled = has_pressure_timer(template) and not session.is_replay_practice
    drain_per_spike = pressure_drain_per_spike(perks)
    pressure_spikes = sum(1 for t in turns_serialized if t["pressure_spike"])

    latest_audio_url = None
    if template.channel == "phone_call" and turns_serialized and session.status == "active":
        last_spoken = next(
            (
                spoken_text(t["counterparty_reply"])
                for t in reversed(turns_serialized)
                if t["action_type"] not in ("tool", "ended")
            ),
            None,
        )
        if last_spoken:
            latest_audio_url = tts_audio_url(
                last_spoken,
                lang=lang,
                urgent=not template.is_real_character,
                speaker=template.counterparty_name,
            )

    return {
        "session_id": str(session.id),
        "latest_audio_url": latest_audio_url,
        "status": session.status,
        "is_daily_challenge": session.is_daily_challenge,
        "is_replay_practice": session.is_replay_practice,
        "channel": template.channel,
        "difficulty": template.difficulty,
        "is_boss_scenario": template.is_boss_scenario,
        "counterparty_name": counterparty_for(template, lang)[0],
        "counterparty_role": counterparty_for(template, lang)[1],
        "uses_authority": template.uses_authority,
        "uses_urgency": template.uses_urgency,
        "title": loc.get("title", template.slug),
        "briefing": loc.get("briefing", ""),
        "workspace_artifact": loc.get("workspace_artifact", {}),
        "verification_tools": [
            {
                "code": vt["code"],
                "label": vt["label"],
                "used": vt["code"] in (session.tools_used or []),
                "output": vt["result"] if vt["code"] in (session.tools_used or []) else "",
            }
            for vt in loc.get("verification_tools", [])
        ],
        "clues": visible_clues,
        "clues_total": len(clues_raw),
        "clues_spotted_count": len(session.clues_spotted or []),
        "turns": turns_serialized,
        "current_choices": curr_stage.get("choices", []),
        "can_submit_verdict": True,
        "effective_time_limit_seconds": effective_time_limit,
        # Pressure countdown = effective limit - drain (each fraudster pressure spike costs
        # PRESSURE_DRAIN_SECONDS, 40% less with Iron Mind).
        "pressure_timer_enabled": pressure_timer_enabled,
        "pressure_spikes": pressure_spikes,
        "pressure_drain_per_spike": drain_per_spike if pressure_timer_enabled else 0,
        "pressure_drain_seconds_total": (
            round(pressure_spikes * drain_per_spike) if pressure_timer_enabled else 0
        ),
        "tactic_options": tactic_choices,
        "early_predicted_tactic": session.early_predicted_tactic,
        # Active Perk Signals!
        "perk_signals": {
            "gut_feeling": (
                loc.get("gut_signal", "")
                if "gut_feeling" in active_perks
                else None
            ),
            "profiler_card": (
                loc.get("profiler_note", "")
                if ("profiler_mode" in active_perks or "the_profiler" in syn_codes)
                else None
            ),
            "attention_sector": (
                template.attention_sector
                if "attention_zone" in active_perks
                else None
            ),
            "urgency_highlight_enabled": "urgency_highlight" in active_perks or pressure_proof,
            "pressure_proof_active": pressure_proof,
            # Awareness Lv.10: how many red flags this case hides (fraud cases only).
            "clue_count": (
                len(clues_raw)
                if "subtle_pulse" in active_perks and clues_raw and not template.is_real_character
                else None
            ),
            "authority_audit_banner": (
                "authority_claim_flag" in active_perks and template.uses_authority
            ),
            "artificial_deadline_warning": (
                ("artificial_deadline_tag" in active_perks or pressure_proof)
                and template.uses_urgency
                and not template.is_real_character
            ),
            "sixth_sense_available": "sixth_sense" in active_perks and not session.used_sixth_sense,
            "quick_verify_available": "quick_verify" in active_perks and not session.used_quick_verify,
            "eagle_eye_available": perks["eagle_eye_available_today"] and not session.used_eagle_eye,
            "take_a_breath_enabled": "take_a_breath" in active_perks,
            "iron_mind_active": "iron_mind" in active_perks,
        },
    }


class StartGameView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        lang = request.data.get("language") or request.user.language or "ru"
        profile = get_or_create_profile(request.user)
        template_id = request.data.get("template_id")
        channel = request.data.get("channel")
        is_daily = bool(request.data.get("is_daily", False))
        replay_session_id = request.data.get("replay_session_id")

        is_replay = False
        if replay_session_id:
            synergies = get_synergies(profile, lang=lang)
            detective_unlocked = any(
                s["code"] == "detective_mode" and s["unlocked"] for s in synergies
            )
            if not detective_unlocked:
                return Response(
                    {"detail": "Detective Mode requires all 4 stats at 25+."},
                    status=status.HTTP_403_FORBIDDEN,
                )
            old_session = GameSession.objects.filter(id=replay_session_id, user=request.user).first()
            if not old_session:
                return Response({"detail": "Past session not found."}, status=status.HTTP_404_NOT_FOUND)
            template = old_session.template
            is_replay = True
        elif is_daily:
            today = timezone.localdate()
            daily = DailyChallenge.objects.filter(challenge_date=today).select_related("template").first()
            if not daily:
                first_t = ScenarioTemplate.objects.filter(is_active=True).first()
                daily = DailyChallenge.objects.create(challenge_date=today, template=first_t)
            template = daily.template
        elif template_id:
            template = ScenarioTemplate.objects.filter(id=template_id, is_active=True).first()
        else:
            eff_rep = 100 if profile.hall_of_fame_unlocked else profile.reputation
            qs = ScenarioTemplate.objects.filter(is_active=True).select_related("season")
            if channel:
                qs = qs.filter(channel=channel)
            today_d = timezone.localdate()
            # Only content this player may play: reputation gates + bosses in their season
            candidates = [
                t for t in qs if t.required_reputation <= eff_rep and t.boss_available_on(today_d)
            ]
            if not candidates:
                candidates = [
                    t
                    for t in ScenarioTemplate.objects.filter(is_active=True, is_boss_scenario=False)
                    if t.required_reputation <= eff_rep
                ]
            # the adaptive algorithm calibrates difficulty by reputation tier
            # (City Legends get only high-difficulty cases, Newcomers the basic ones).
            preferred = reputation_difficulty_band(eff_rep)
            pool = [t for t in candidates if t.difficulty in preferred] or candidates
            pool.sort(key=lambda t: abs(t.scenario_elo - profile.elo))
            # Pick varied scenario among top matches based on games played
            idx = profile.total_games % max(1, min(4, len(pool)))
            template = pool[idx] if pool else None

        if not template:
            return Response({"detail": "No scenario found."}, status=status.HTTP_404_NOT_FOUND)

        eff_rep = 100 if profile.hall_of_fame_unlocked else profile.reputation
        if not is_replay and not template.boss_available_on(timezone.localdate()):
            return Response(
                {"detail": "This seasonal boss is not available outside its season."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if not is_replay and eff_rep < template.required_reputation:
            return Response(
                {"detail": f"Reputation {template.required_reputation}+ required."},
                status=status.HTTP_403_FORBIDDEN,
            )

        session = GameSession.objects.create(
            user=request.user,
            template=template,
            is_daily_challenge=is_daily,
            is_replay_practice=is_replay,
            scenario_elo=template.scenario_elo,
            elo_before=profile.elo,
            elo_after=profile.elo,
        )

        # Create opening turn from stage 0 incoming message
        loc = template.translations.get(lang) or template.translations.get("en", {})
        stages = loc.get("stages", [])
        opening_msg = (
            stages[0]["incoming"]
            if stages
            else loc.get("briefing", "Session connected.")
        )
        SessionTurn.objects.create(
            session=session,
            turn_number=1,
            action_type="system",
            player_input="[Session Opened]",
            counterparty_reply=opening_msg,
            pressure_spike=bool(template.uses_urgency and not template.is_real_character),
        )

        return Response(
            {"session": _serialize_session_state(session, profile, lang=lang)},
            status=status.HTTP_201_CREATED,
        )


class SessionActionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, session_id):
        lang = request.data.get("language") or request.user.language or "ru"
        profile = get_or_create_profile(request.user)
        session = (
            GameSession.objects.select_related("template")
            .filter(id=session_id, user=request.user)
            .first()
        )
        if not session or session.status != GameSession.Status.ACTIVE:
            return Response({"detail": "Active session not found."}, status=status.HTTP_404_NOT_FOUND)

        action_type = request.data.get("action_type", "choice")
        template = session.template
        loc = template.translations.get(lang) or template.translations.get("en", {})
        extra_payload: dict = {}

        # 1. Spot Clue Hotspot directly in Email / Document / Wire Workspace!
        if action_type == "spot_clue":
            clue_id = str(request.data.get("clue_id", "")).strip()
            valid_ids = {c["id"] for c in loc.get("clues", [])}
            spotted = list(session.clues_spotted or [])
            if clue_id in valid_ids and clue_id not in spotted:
                spotted.append(clue_id)
                session.clues_spotted = spotted
                self_found = list(session.clues_self_found or [])
                if clue_id not in self_found:
                    self_found.append(clue_id)
                session.clues_self_found = self_found
                session.save(update_fields=["clues_spotted", "clues_self_found"])
            return Response(
                {
                    "session": _serialize_session_state(session, profile, lang=lang),
                    "extra": {"spotted_clue_id": clue_id},
                }
            )

        # 2. Early Fraud Type Prediction (Intuition growth!)
        if action_type == "predict_tactic":
            tactic_code = str(request.data.get("tactic_code", "")).strip()
            if session.turns.count() <= 4 and not session.early_predicted_tactic:
                session.early_predicted_tactic = tactic_code
                session.save(update_fields=["early_predicted_tactic"])
            return Response(
                {
                    "session": _serialize_session_state(session, profile, lang=lang),
                    "extra": {"predicted": tactic_code},
                }
            )

        # 3. Active Layer 2 Perks: Eagle Eye (10s timer freeze) or Sixth Sense (1-word read)
        if action_type == "perk":
            perk_code = str(request.data.get("perk_code", "")).strip()
            perks = get_unlocked_perks(profile, lang=lang)
            if perk_code == "eagle_eye" and perks["eagle_eye_available_today"] and not session.used_eagle_eye:
                session.used_eagle_eye = True
                session.save(update_fields=["used_eagle_eye"])
                profile.eagle_eye_last_used_date = timezone.localdate()
                profile.save(update_fields=["eagle_eye_last_used_date"])
                extra_payload["eagle_eye_freeze_seconds"] = 10
            elif perk_code == "sixth_sense" and "sixth_sense" in perks["active_codes"] and not session.used_sixth_sense:
                session.used_sixth_sense = True
                session.save(update_fields=["used_sixth_sense"])
                words = {
                    "uz": "HAQIQIY" if template.is_real_character else "SOXTA",
                    "ru": "ШТАТНО" if template.is_real_character else "ОБМАН",
                    "en": "LEGIT" if template.is_real_character else "FAKE",
                }
                extra_payload["sixth_sense_word"] = words.get(lang, words["en"])
            return Response(
                {"session": _serialize_session_state(session, profile, lang=lang), "extra": extra_payload}
            )

        # 4. Forensic Verification Tool (supports Speed Lv.35 Quick Verify zero-turn execution!)
        if action_type == "tool":
            tool_code = str(request.data.get("tool_code", "")).strip()
            use_quick = bool(request.data.get("quick_verify", False))
            perks = get_unlocked_perks(profile, lang=lang)
            tool_def = next(
                (vt for vt in loc.get("verification_tools", []) if vt["code"] == tool_code),
                None,
            )
            if tool_def:
                tools_used = list(session.tools_used or [])
                if tool_code not in tools_used:
                    tools_used.append(tool_code)
                    session.tools_used = tools_used

                clue_id = tool_def.get("reveals_clue_id", "")
                spotted = list(session.clues_spotted or [])
                if clue_id and clue_id not in spotted and not template.is_real_character:
                    spotted.append(clue_id)
                    session.clues_spotted = spotted

                if use_quick and "quick_verify" in perks["active_codes"] and not session.used_quick_verify:
                    session.used_quick_verify = True
                    session.save()
                    extra_payload["quick_verify_instant"] = True
                    extra_payload["tool_output"] = tool_def["result"]
                else:
                    next_turn_num = session.turns.count() + 1
                    SessionTurn.objects.create(
                        session=session,
                        turn_number=next_turn_num,
                        action_type="tool",
                        player_input=f"[{tool_def['label']}]",
                        counterparty_reply=tool_def["result"],
                        revealed_clue_id=clue_id if not template.is_real_character else "",
                        pressure_spike=False,
                    )
                    session.save()
            return Response(
                {"session": _serialize_session_state(session, profile, lang=lang), "extra": extra_payload}
            )

        # 5. Dialogue Choice or Free-Text Interrogation Turn
        player_text = str(request.data.get("input_text", "")).strip()
        if not player_text:
            return Response({"detail": "Empty input."}, status=status.HTTP_400_BAD_REQUEST)

        # The fraudster already gave up: the line is closed, nothing more comes back.
        if session.counterparty_gave_up:
            SessionTurn.objects.create(
                session=session,
                turn_number=session.turns.count() + 1,
                action_type="ended",
                player_input=player_text,
                counterparty_reply=LINE_CLOSED_TEXT.get(lang, LINE_CLOSED_TEXT["en"]),
                pressure_spike=False,
            )
            return Response(
                {
                    "session": _serialize_session_state(session, profile, lang=lang),
                    "extra": {"counterparty_gave_up": True, "next_choices": []},
                }
            )

        # Resilience counter: only a verification/refusal reply to a turn where the
        # fraudster actually applied pressure counts as resisting manipulation.
        last_turn = session.turns.order_by("-turn_number").first()
        under_pressure = bool(last_turn and last_turn.pressure_spike) and not template.is_real_character
        if under_pressure and _is_resistance_reply(player_text):
            session.resisted_pressure_count += 1

        eff_rep = 100 if profile.hall_of_fame_unlocked else profile.reputation
        if not template.is_real_character and fraudster_gives_up(
            eff_rep, count_fraudster_messages(session), session.resisted_pressure_count
        ):
            # against low-reputation players fraudsters are poorly prepared and
            # give up easily (enforced here for every AI engine).
            ai_out = {
                "reply": FRAUDSTER_GIVE_UP_TEXT.get(lang, FRAUDSTER_GIVE_UP_TEXT["en"]),
                "choices": [],
                "pressure_spike": False,
                "revealed_clue_id": "",
            }
            session.counterparty_gave_up = True
            extra_payload["counterparty_gave_up"] = True
        elif template.channel == ScenarioTemplate.Channel.PHONE_CALL:
            ai_out = scripted_call_turn(template=template, stage_index=session.stage_index, lang=lang)
            if ai_out is None:
                # The caller already said the last line of the script: the call is over.
                SessionTurn.objects.create(
                    session=session,
                    turn_number=session.turns.count() + 1,
                    action_type="ended",
                    player_input=player_text,
                    counterparty_reply=LINE_CLOSED_TEXT.get(lang, LINE_CLOSED_TEXT["en"]),
                    pressure_spike=False,
                )
                session.save()
                return Response(
                    {
                        "session": _serialize_session_state(session, profile, lang=lang),
                        "extra": {"call_ended": True, "next_choices": []},
                    }
                )
        else:
            # Each turn is one exchange: the player's line, then the counterparty's reply.
            history = []
            for t in session.turns.all():
                if t.action_type == "tool":
                    continue
                if t.player_input:
                    history.append({"role": "user", "content": t.player_input})
                if t.counterparty_reply:
                    history.append({"role": "assistant", "content": t.counterparty_reply})
            ai_out = generate_counterparty_turn(
                template=template,
                profile=profile,
                stage_index=session.stage_index,
                player_input=player_text,
                conversation_history=history,
                lang=lang,
            )

        revealed_cid = ai_out.get("revealed_clue_id", "")
        spotted = list(session.clues_spotted or [])
        if revealed_cid and revealed_cid not in spotted and not template.is_real_character:
            spotted.append(revealed_cid)
            session.clues_spotted = spotted
            # The player's own question pulled this clue out, so it counts as found by them.
            self_found = list(session.clues_self_found or [])
            if revealed_cid not in self_found:
                self_found.append(revealed_cid)
            session.clues_self_found = self_found

        next_turn_num = session.turns.count() + 1
        SessionTurn.objects.create(
            session=session,
            turn_number=next_turn_num,
            action_type=action_type,
            player_input=player_text,
            counterparty_reply=ai_out["reply"],
            revealed_clue_id=revealed_cid,
            pressure_spike=ai_out["pressure_spike"],
        )
        session.stage_index += 1
        session.save()

        # Resilience Lv.35: after 3+ pressure spikes, trigger 2s Cognitive Reset pause!
        pressure_count = session.turns.filter(pressure_spike=True).count()
        perks = get_unlocked_perks(profile, lang=lang)
        if "take_a_breath" in perks["active_codes"] and pressure_count >= 3 and pressure_count % 3 == 0:
            extra_payload["trigger_take_a_breath_pause"] = True

        return Response(
            {
                "session": _serialize_session_state(session, profile, lang=lang),
                "extra": {**extra_payload, "next_choices": ai_out["choices"]},
            }
        )


class SubmitVerdictView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, session_id):
        # On a weak connection the phone may lose the answer and send the verdict again.
        # The repeat gets the same result instead of "session not found".
        key = f"verdict-result:{request.user.pk}:{session_id}"
        stored = cache.get(key)
        if stored is not None:
            return Response(stored)
        response = self._submit(request, session_id)
        if response.status_code == 200:
            cache.set(key, response.data, 60 * 60)
        return response

    def _submit(self, request, session_id):
        lang = request.data.get("language") or request.user.language or "ru"
        profile = get_or_create_profile(request.user)
        session = (
            GameSession.objects.select_related("template")
            .filter(id=session_id, user=request.user)
            .first()
        )
        if not session or session.status != GameSession.Status.ACTIVE:
            return Response({"detail": "Active session not found."}, status=status.HTTP_404_NOT_FOUND)

        verdict = str(request.data.get("verdict", "")).strip()  # real_employee | fraudster
        tactic_selected = str(request.data.get("tactic_code", "")).strip()
        # Duration is measured on the server (client value is not trusted for Speed growth)
        duration_sec = max(1, int((timezone.now() - session.started_at).total_seconds()))
        if session.used_eagle_eye:
            duration_sec = max(1, duration_sec - 10)  # Eagle Eye freezes all timers for 10s

        template = session.template

        # Pressure countdown outcome (phone / wire / boss cases). Every fraudster pressure spike
        # drains the clock; Iron Mind softens the drain by 40%. Take-a-Breath pauses (2s each)
        # do not count against the player.
        perks_now = get_unlocked_perks(profile, lang=lang)
        pressure_timed_out = False
        if has_pressure_timer(template) and not session.is_replay_practice:
            spikes = session.turns.filter(pressure_spike=True).count()
            breath_pauses = spikes // 3 if "take_a_breath" in perks_now["active_codes"] else 0
            limit = template.time_limit_seconds / perks_now["timer_speed_multiplier"]
            limit -= spikes * pressure_drain_per_spike(perks_now)
            pressure_timed_out = (duration_sec - 2 * breath_pauses) > limit
        loc = template.translations.get(lang) or template.translations.get("en", {})
        clues_defs = loc.get("clues", [])
        clues_map = {c["id"]: c for c in clues_defs}
        spotted_ids = set(session.clues_spotted or [])

        verdict_correct = (
            (verdict == "real_employee" and template.is_real_character)
            or (verdict == "fraudster" and not template.is_real_character)
        )
        expected_tactic = "legitimate_protocol" if template.is_real_character else template.primary_tactic_code
        tactic_correct = bool(tactic_selected and tactic_selected == expected_tactic)

        today = timezone.localdate()
        already_cleared = GameSession.objects.filter(
            user=request.user,
            template=template,
            status=GameSession.Status.COMPLETED,
            verdict_correct=True,
        ).exclude(id=session.id).exists()

        # Allow today's Daily Challenge to award XP once even if its underlying template was seen earlier
        if session.is_daily_challenge:
            daily_obj = DailyChallenge.objects.filter(challenge_date=today).first()
            if daily_obj and not DailyCompletion.objects.filter(user=request.user, daily_challenge=daily_obj).exists():
                already_cleared = False

        # Repeat runs of an already-solved task OR free Detective Replay do NOT award XP, Level, ELO, or Stats!
        if session.is_replay_practice or already_cleared:
            # Practising still counts as playing today (no XP/ELO/stats though)
            repeat_streak_extended = extend_daily_streak(profile, today)
            update_perfect_days(profile, template, verdict_correct, today)
            profile.save(
                update_fields=[
                    "current_streak",
                    "best_streak",
                    "last_played_date",
                    "had_mistake_today",
                    "consecutive_perfect_days",
                    "last_perfect_date",
                ]
            )
            practice_unlocked = evaluate_and_award_achievements(profile)
            session.status = GameSession.Status.COMPLETED
            session.verdict_given = verdict
            session.tactic_selected = tactic_selected
            session.verdict_correct = verdict_correct
            session.duration_seconds = duration_sec
            session.xp_earned = 0
            session.score_total = 0
            session.elo_after = profile.elo
            session.completed_at = timezone.now()
            session.debrief_summary = loc.get("debrief", "")
            session.save()
            return Response(
                {
                    "verdict_correct": verdict_correct,
                    "is_replay_practice": True,
                    "is_repeat_practice": True,
                    "streak_extended_today": repeat_streak_extended,
                    "expected_tactic": expected_tactic,
                    "tactic_correct": tactic_correct,
                    "xp_earned": 0,
                    "elo_before": profile.elo,
                    "elo_after": profile.elo,
                    "score_breakdown": {"base": 0, "clues": 0, "speed": 0, "tactic": 0, "streak": 0, "total": 0},
                    "stat_contributions": [],
                    "debrief_summary": loc.get("debrief", ""),
                    "clues_all": [
                        {**c, "spotted": c["id"] in spotted_ids} for c in clues_defs
                    ],
                    "newly_unlocked_achievements": practice_unlocked,
                    "user": serialize_full_user(request.user, lang_override=lang),
                }
            )

        # 1. Score & XP Calculation (Deterministic Reward Matching Preview!)
        # Cases no longer award XP - progress is measured by Reputation and the 4 skills only.
        base_xp = 0
        clue_xp = 0
        # A pressure timeout means the fraudster's clock won: no Speed / Resilience growth.
        faster_than_avg = (
            verdict_correct and not pressure_timed_out and duration_sec < template.avg_completion_seconds
        )
        speed_xp = 0
        tactic_xp = 0
        daily_xp = 0
        streak_xp = 0
        hint_penalty = 0

        total_xp_gained = 0

        # 2. Layer 2 RPG Character Stats Growth & Transparent Contributions
        stat_logs_payload = []

        def _award_stat(stat_key: str, pts: int, en_r: str, ru_r: str, uz_r: str):
            if pts <= 0:
                return
            old_v = getattr(profile, stat_key)
            new_v = min(50, old_v + pts)
            actual = new_v - old_v
            setattr(profile, stat_key, new_v)
            StatContributionLog.objects.create(
                user=request.user,
                session_id=session.id,
                stat_name=stat_key,
                delta=pts,
                reason_en=en_r,
                reason_ru=ru_r,
                reason_uz=uz_r,
            )
            stat_logs_payload.append(
                {
                    "stat": stat_key,
                    "delta": pts,
                    "applied_delta": actual,
                    "new_value": new_v,
                    "reason": {"en": en_r, "ru": ru_r, "uz": uz_r}.get(lang, uz_r),
                }
            )

        # AWARENESS (GDD): +2 per obvious clue, +8 per subtle clue found "without being prompted":
        # marked by the player or drawn out by their own questions in the dialogue. Clues that a
        # verification tool hands over still count for Sherlock / clue rate, not for Awareness.
        self_found_ids = set(session.clues_self_found or []) & spotted_ids
        obvious_cnt = sum(1 for cid in self_found_ids if cid in clues_map and not clues_map[cid].get("subtle"))
        subtle_cnt = sum(1 for cid in self_found_ids if cid in clues_map and clues_map[cid].get("subtle"))
        if obvious_cnt > 0:
            _award_stat(
                "awareness",
                obvious_cnt * 2,
                f"Identified {obvious_cnt} forensic red flag(s)",
                f"Обнаружено базовых улик: {obvious_cnt}",
                f"{obvious_cnt} ta asosiy shubhali belgi aniqlandi",
            )
        if subtle_cnt > 0:
            _award_stat(
                "awareness",
                subtle_cnt * 8,
                f"Caught {subtle_cnt} subtle hidden anomaly!",
                f"Найдена скрытая тонкая аномалия ({subtle_cnt})!",
                f"{subtle_cnt} ta yashirin nozik anomaliya fosh etildi!",
            )

        # INTUITION: Correct verdict with zero verification tools OR accurate early fraud prediction!
        used_tools_cnt = len(session.tools_used or [])
        if verdict_correct and used_tools_cnt == 0:
            _award_stat(
                "intuition",
                4,
                "Pure behavioral judgment without diagnostic tools",
                "Верный вердикт на чистой поведенческой оценке без утилит",
                "Qo'shimcha asboblarsiz sof xulq-atvor tahlili orqali to'g'ri hukm",
            )
        if (
            verdict_correct
            and session.early_predicted_tactic
            and session.early_predicted_tactic == expected_tactic
        ):
            _award_stat(
                "intuition",
                5,
                "Predicted exact manipulation tactic within first 3 turns",
                "Точное предсказание тактики в начале диалога",
                "Suhbat boshidayoq manipulyatsiya uslubi aniq topildi",
            )

        # SPEED: Strictly requires accuracy! Fast completion + decisive tool verification
        if faster_than_avg:
            ratio_saved = max(0.15, 1.0 - (duration_sec / max(30, template.avg_completion_seconds)))
            spd_pts = max(2, min(6, round(ratio_saved * 7)))
            _award_stat(
                "speed",
                spd_pts,
                f"Solved accurately in {duration_sec}s (faster than {template.avg_completion_seconds}s benchmark)",
                f"Точное решение за {duration_sec} сек. (быстрее нормы {template.avg_completion_seconds} сек.)",
                f"{duration_sec} soniyada aniq yechildi (me'yor {template.avg_completion_seconds}s dan tez)",
            )
        if verdict_correct and not pressure_timed_out and used_tools_cnt >= 1 and session.turns.count() <= 4:
            _award_stat(
                "speed",
                2,
                "Immediate verification protocol without hesitation",
                "Мгновенный запуск проверки без колебаний",
                "Ikkilanmasdan darhol tekshiruv protokoli qo'llandi",
            )

        # RESILIENCE: Resisting manipulation / urgency / authority tactics and submitting right verdict!
        if verdict_correct and not pressure_timed_out and session.resisted_pressure_count > 0:
            res_pts = min(7, session.resisted_pressure_count * 2 + (1 if template.uses_authority else 0))
            _award_stat(
                "resilience",
                res_pts,
                "Held ground against social pressure and authority manipulation",
                "Устойчивость к социальному давлению и манипуляции авторитетом",
                "Bosim va avtoritet manipulyatsiyasiga qarshi qat'iy turildi",
            )

        # 3. Update Profile Counters, Streaks, ELO & Levels
        elo_before = profile.elo
        elo_delta = calculate_elo_delta(
            elo_before,
            template.scenario_elo,
            verdict_correct,
            profile.current_level,
            profile.placement_games_played,
        )
        profile.elo = max(400, min(2400, elo_before + elo_delta))
        profile.total_xp += total_xp_gained
        lvl_info = compute_level_info(profile.total_xp)
        profile.current_level = lvl_info["level"]

        profile.total_games += 1
        if profile.placement_games_played < 5:
            profile.placement_games_played += 1

        if verdict_correct:
            profile.correct_verdicts += 1

        profile.accuracy_pct = round((profile.correct_verdicts / profile.total_games) * 100, 2)
        profile.total_clues_found += len(spotted_ids)
        profile.total_clues_available += len(clues_defs)

        # Daily play streak: the first completed scenario of the day extends it ( "completed
        # at least one scenario each day" - a wrong verdict still counts as playing).
        today = timezone.localdate()
        streak_extended_today = extend_daily_streak(profile, today)

        # Sherlock streak (100% clues found)
        found_all_clues = len(clues_defs) > 0 and len(spotted_ids) >= len(clues_defs)
        if found_all_clues and verdict_correct:
            profile.perfect_clue_streak += 1
        else:
            profile.perfect_clue_streak = 0

        # Pressure Cooker counter
        if verdict_correct and not template.is_real_character and template.uses_urgency:
            profile.urgency_wins_count += 1

        # Pattern Recognized tactic counter
        if verdict_correct and not template.is_real_character and tactic_correct:
            tc = dict(profile.tactic_counts or {})
            tc[template.primary_tactic_code] = tc.get(template.primary_tactic_code, 0) + 1
            profile.tactic_counts = tc

        # Unbreakable 30-day perfect streak (Medium+ difficulty)
        update_perfect_days(profile, template, verdict_correct, today)

        # Seasonal Final Boss & Serial Slayer title: bosses of 3 consecutive seasons defeated.
        # A loss inside a season does not break the chain - only skipping a season does.
        if template.is_boss_scenario and verdict_correct and template.season_id:
            season_no = template.season.number
            last_no = profile.last_boss_season_won
            if last_no != season_no:
                if last_no is not None and season_no == last_no + 1:
                    profile.consecutive_boss_wins += 1
                else:
                    profile.consecutive_boss_wins = 1
                profile.last_boss_season_won = season_no
            if profile.consecutive_boss_wins >= 3 and not request.user.has_serial_slayer_title:
                request.user.has_serial_slayer_title = True
                request.user.save(update_fields=["has_serial_slayer_title"])

        # Daily Challenge completion
        if session.is_daily_challenge:
            daily = DailyChallenge.objects.filter(challenge_date=today).first()
            if daily and not DailyCompletion.objects.filter(user=request.user, daily_challenge=daily).exists():
                DailyCompletion.objects.create(
                    user=request.user, daily_challenge=daily, score=total_xp_gained
                )
                daily.total_completions += 1
                daily.save(update_fields=["total_completions"])
                profile.community_challenges_completed += 1

        profile.save()

        # Force initial Reputation calculation right as Calibration completes (5th game) or first game
        force_rep = profile.total_games <= 5
        recalculate_reputation(profile, force=force_rep)

        # Save session summary
        breakdown = {
            "base": base_xp,
            "clues": clue_xp,
            "speed": speed_xp,
            "tactic": tactic_xp,
            "daily": daily_xp,
            "streak": streak_xp,
            "hint_penalty": hint_penalty,
            "total": total_xp_gained,
        }
        session.status = GameSession.Status.COMPLETED
        session.verdict_given = verdict
        session.tactic_selected = tactic_selected
        session.verdict_correct = verdict_correct
        session.duration_seconds = duration_sec
        session.score_total = total_xp_gained * 10
        session.xp_earned = total_xp_gained
        session.elo_after = profile.elo
        session.score_breakdown = breakdown
        session.stat_gains = {item["stat"]: item["delta"] for item in stat_logs_payload}
        session.debrief_summary = loc.get("debrief", "")
        session.completed_at = timezone.now()
        session.save()

        # Solved cases feed the Cactus companion's energy (the fuel its AI answers spend).
        from apps.companion import energy as pet_energy
        from apps.companion.tiers import level_for as pet_level_for

        pet_level = pet_level_for(profile.reputation, profile.hall_of_fame_unlocked)["level"]
        pet_gain = pet_energy.CASE_RECHARGE if verdict_correct else pet_energy.WRONG_CASE_RECHARGE
        pet_energy_now = pet_energy.recharge(request.user, pet_level, pet_gain)

        # City Activity Feed for Rep 70+ detectives
        if profile.reputation > 70 and verdict_correct:  # GDD: players *above* Reputation 70
            title_en = template.translations.get("en", {}).get("title", template.slug)
            title_ru = template.translations.get("ru", {}).get("title", title_en)
            title_uz = template.translations.get("uz", {}).get("title", title_en)
            uname = request.user.display_name or request.user.username
            CityActivity.objects.create(
                user=request.user,
                organization=request.user.organization,
                event_type="boss_slain" if template.is_boss_scenario else "high_rep_case",
                headline_en=f"{uname} cracked '{title_en}'",
                headline_ru=f"{uname} раскрыл дело «{title_ru}»",
                headline_uz=f"{uname} «{title_uz}» ishini fosh etdi",
                metadata={"channel": template.channel, "difficulty": template.difficulty},
            )

        # Evaluate all 11 Achievements!
        # Trollmaster counts messages the fraudster actually sent (not tool results / closed line)
        turns_count = count_fraudster_messages(session)
        pressure_tactics_used = session.turns.filter(pressure_spike=True).count()
        unlocked_achievements = evaluate_and_award_achievements(
            profile,
            session=session,
            turns_count=turns_count,
            found_all_clues=found_all_clues,
            used_urgency=template.uses_urgency,
            is_boss_scenario=template.is_boss_scenario,
        )

        # Awareness Lv.20: Missed Clue Map unlocked!
        perks = get_unlocked_perks(profile, lang=lang)
        show_missed_locations = "missed_clue_map" in perks["active_codes"]

        return Response(
            {
                "verdict_correct": verdict_correct,
                "is_repeat_practice": False,
                "streak_extended_today": streak_extended_today,
                "is_real_character": template.is_real_character,
                "expected_tactic": expected_tactic,
                "tactic_correct": tactic_correct,
                "xp_earned": total_xp_gained,
                "elo_before": elo_before,
                "elo_after": profile.elo,
                "score_breakdown": breakdown,
                "stat_contributions": stat_logs_payload,
                "debrief_summary": loc.get("debrief", ""),
                "show_missed_clue_locations": show_missed_locations,
                "pet_energy_gained": pet_gain,
                "pet_energy": pet_energy_now,
                "pet_energy_max": pet_energy.capacity(max(pet_level, 1)),
                "pressure_timed_out": pressure_timed_out,
                "clues_all": [
                    {
                        "id": c["id"],
                        "zone": c.get("zone", "body"),
                        "subtle": bool(c.get("subtle", False)),
                        "text": c["text"],
                        "spotted": c["id"] in spotted_ids,
                    }
                    for c in clues_defs
                ],
                "turns_count": turns_count,
                "fraudster_messages": turns_count,
                "pressure_tactics_used": pressure_tactics_used,
                "counterparty_gave_up": session.counterparty_gave_up,
                "newly_unlocked_achievements": unlocked_achievements,
                "user": serialize_full_user(request.user, lang_override=lang),
            }
        )


class GameHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        lang = request.query_params.get("lang") or request.user.language or "ru"
        profile = get_or_create_profile(request.user)
        synergies = get_synergies(profile, lang=lang)
        detective_mode = any(s["code"] == "detective_mode" and s["unlocked"] for s in synergies)

        sessions = (
            GameSession.objects.select_related("template")
            .filter(user=request.user, status=GameSession.Status.COMPLETED)[:25]
        )
        items = []
        for s in sessions:
            loc = s.template.translations.get(lang) or s.template.translations.get("en", {})
            items.append(
                {
                    "session_id": str(s.id),
                    "template_id": str(s.template_id),
                    "title": loc.get("title", s.template.slug),
                    "channel": s.template.channel,
                    "difficulty": s.template.difficulty,
                    "verdict_correct": s.verdict_correct,
                    "xp_earned": s.xp_earned,
                    "duration_seconds": s.duration_seconds,
                    "clues_spotted": len(s.clues_spotted or []),
                    "clues_total": len(loc.get("clues", [])),
                    "completed_at": s.completed_at.isoformat() if s.completed_at else None,
                    "can_replay_detective_mode": detective_mode,
                }
            )
        return Response({"detective_mode_unlocked": detective_mode, "sessions": items})
