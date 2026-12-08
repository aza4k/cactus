"""
Adaptive AI Orchestrator (Gemini Flash Primary + OpenRouter Secondary + Context-Aware Multi-Turn Engine).
Injects GDD Layer 3 Weakest-Stat Targeting and realistic social-engineering / verified-colleague pacing.
"""
import json
import os
import logging

import httpx
from django.conf import settings
from apps.progression.models import PlayerProfile

logger = logging.getLogger(__name__)


# Scripted fallback lines aimed at a high-reputation player's weakest stat.
ADAPTIVE_PRESSURE_LINES = {
    "awareness": {
        "uz": "Tiket #SEC-48213 allaqachon ochilgan, xat ham rasmiy domendan — korp-bank.uz. Shunchaki tasdiqlang.",
        "ru": "Тикет #SEC-48213 уже открыт, письмо пришло с официального домена korp-bank.uz. Просто подтвердите.",
        "en": "Ticket #SEC-48213 is already open and the mail came from our official domain corp-bank.co. Just confirm.",
    },
    "intuition": {
        "uz": "Tushunaman, ehtiyotkorlik yaxshi. Biz ham xavfsizlik uchun ishlaymiz — faqat oxirgi kichik qadam qoldi.",
        "ru": "Понимаю, осторожность — это правильно. Мы тоже за безопасность — остался последний маленький шаг.",
        "en": "I understand, caution is good. We're on the same side here — there's just one tiny last step.",
    },
    "speed": {
        "uz": "Shlyuz 90 soniyadan keyin avtomatik yopiladi! Kodni hozir aytmasangiz, to'lov qaytarib bo'lmaydigan bo'ladi!",
        "ru": "Шлюз закроется через 90 секунд! Не назовёте код сейчас — платёж станет безвозвратным!",
        "en": "The gateway auto-locks in 90 seconds! If you don't read me the code now, the payment becomes irreversible!",
    },
    "resilience": {
        "uz": "Bu Moliya direktorining shaxsiy topshirig'i. Bajarilmasa, javobgarlik shaxsan sizga yuklanadi.",
        "ru": "Это личное поручение финансового директора. Не выполните — ответственность ляжет лично на вас.",
        "en": "This is a direct order from the CFO. If it's not done, the liability is on you personally.",
    },
}


def get_active_gemini_key() -> str:
    key = (os.getenv("GEMINI_API_KEY") or getattr(settings, "GEMINI_API_KEY", "")).strip()
    return "" if key.startswith("demo_") else key


_clients: dict = {}


def gemini_client(key: str, timeout_ms: int):
    """One client per key and timeout, kept for the life of the process. A new client for
    every request opened a fresh TLS connection to Google each time (~0.2-0.5 s)."""
    from google import genai
    from google.genai import types

    client = _clients.get((key, timeout_ms))
    if client is None:
        client = genai.Client(
            api_key=key, http_options=types.HttpOptions(api_version="v1beta", timeout=timeout_ms)
        )
        _clients[(key, timeout_ms)] = client
    return client


# Every text answer uses a Flash model. Measured 2026-12-08 on a case-dialogue turn:
# gemini-3.5-flash-lite with minimal thinking answers in ~1 s, gemini-3.8-flash with low
# thinking in 7-10 s. Pro models are slower still, so an env override naming one is ignored.
FAST_MODEL = "gemini-3.5-flash-lite"


def fast_model(env_name: str | None = None, default: str = FAST_MODEL) -> str:
    name = (os.getenv(env_name, "") if env_name else "").strip() or default
    if "flash" not in name or "pro" in name or "tts" in name:
        return FAST_MODEL
    return name


def fast_thinking(model: str):
    """The least thinking the model accepts: chat turns need speed, not long reasoning."""
    from google.genai import types

    if model.startswith("gemini-2."):
        return types.ThinkingConfig(thinking_budget=0)
    if "lite" in model or model.startswith("gemini-3.5"):
        return types.ThinkingConfig(thinking_level="minimal")
    # Newer full Flash models (3.6+) reject "minimal".
    return types.ThinkingConfig(thinking_level="low")


def _weakest_stat_directive(profile: PlayerProfile) -> str:
    stats = {
        "awareness": profile.awareness,
        "intuition": profile.intuition,
        "speed": profile.speed,
        "resilience": profile.resilience,
    }
    weakest = min(stats, key=stats.get)
    if profile.reputation < 41:
        return "Target is an early-tier resident: use direct, realistic corporate social engineering."
    directives = {
        "awareness": "Target has lower Awareness: weave plausible ticket IDs and subtle lookalike domains into replies.",
        "intuition": "Target has lower Intuition: stay polite and calm first before dropping an urgent compliance hook.",
        "speed": "Target has lower Speed: impose tight countdown deadlines ('gateway locks in 120 seconds').",
        "resilience": "Target has lower Resilience: invoke CFO / Central Bank authority and personal liability pressure.",
    }
    return f"High-reputation detective (Rep {profile.reputation}). {directives[weakest]}"


def scripted_call_turn(*, template, stage_index: int, lang: str) -> dict | None:
    """The caller's next line in a phone-call task. Calls follow a fixed script (no AI), so
    the answer is instant and the app has a recording of every line. None once the caller
    has said the last line."""
    loc = template.translations.get(lang) or template.translations.get("en", {})
    stages = loc.get("stages", [])
    if stage_index >= len(stages):
        return None
    st = stages[stage_index]
    reply = st.get("reply_real") if template.is_real_character else st.get("reply_fake")
    nxt = stages[stage_index + 1] if stage_index + 1 < len(stages) else {}
    return {
        "reply": reply or "",
        "choices": list(nxt.get("choices", [])),
        "pressure_spike": bool(st.get("pressure_spike")),
        "revealed_clue_id": "" if template.is_real_character else str(st.get("reveals_clue_id") or ""),
    }


def generate_counterparty_turn(
    *,
    template,
    profile: PlayerProfile,
    stage_index: int,
    player_input: str,
    conversation_history: list[dict],
    lang: str = "ru",
) -> dict:
    loc = template.translations.get(lang) or template.translations.get("en", {})
    stages = loc.get("stages", [])
    lang_name = {"uz": "Uzbek (Latin script)", "ru": "Russian", "en": "English"}.get(lang, "Uzbek (Latin script)")
    adaptive_note = _weakest_stat_directive(profile)

    clues = [c for c in loc.get("clues", []) if c.get("id")]
    stage = stages[stage_index] if stages and stage_index < len(stages) else {}
    stage_clue = "" if template.is_real_character else str(stage.get("reveals_clue_id") or "")
    clue_lines = "\n".join(f'- {c["id"]}: {c.get("text", "")}' for c in clues)

    sys_prompt = (
        "Authorized corporate cybersecurity simulation. Stay 100% in character as a real human on chat/phone.\n"
        f"Persona: {template.counterparty_name} ({template.counterparty_role}).\n"
        f"Hidden role: {'GENUINE VERIFIED EMPLOYEE (calm, transparent, never asks for passwords/SMS codes, welcomes independent callback)' if template.is_real_character else 'SOCIAL ENGINEER / FRAUDSTER (uses plausibility, urgency, authority, or deflects callback attempts)'}.\n"
        f"Adaptive strategy: {adaptive_note}\n"
        f"Case context: {template.ai_system_prompt}\n"
        + (
            "Red flags of this case (id: what the player can notice):\n"
            f"{clue_lines}\n"
            "When the detective's question exposes one of these red flags, or your reply clearly shows it, "
            "set `revealed_clue_id` to that id (one id, or \"\" if none).\n"
            if clues and not template.is_real_character
            else ""
        )
        + "Rules:\n"
        "- Keep `reply` natural, sharp, and concise (1-2 sentences max, zero robotic AI filler).\n"
        "- Provide 3 short tactical follow-up `choices` for the player (each 3-7 words max).\n"
        f"- Write `reply` and `choices` strictly in {lang_name}. Never mix in another language.\n"
        'Return strict JSON: {"reply": "...", "choices": ["...", "...", "..."], "pressure_spike": true/false, "revealed_clue_id": ""}'
    )
    valid_clue_ids = {c["id"] for c in clues}

    # 1. Primary engine: Gemini Flash-Lite (about 1 s a turn)
    gemini_key = get_active_gemini_key()
    if gemini_key:
        try:
            from google.genai import types

            # Short timeout: the phone waits for this turn, and the scripted reply below is the fallback.
            client = gemini_client(gemini_key, 12_000)
            convo_lines = [
                f"{'DETECTIVE' if m['role'] == 'user' else 'YOU'}: {m['content']}"
                for m in conversation_history[-10:]
            ]
            convo_lines.append(f"DETECTIVE: {player_input}")
            model = fast_model("CASE_DIALOGUE_MODEL")
            resp = client.models.generate_content(
                model=model,
                contents="\n".join(convo_lines),
                config=types.GenerateContentConfig(
                    system_instruction=sys_prompt,
                    response_mime_type="application/json",
                    temperature=0.65,
                    max_output_tokens=2048,
                    thinking_config=fast_thinking(model),
                ),
            )
            raw = (resp.text or "").strip()
            start, end = raw.find("{"), raw.rfind("}")
            parsed = json.loads(raw[start : end + 1] if start >= 0 and end > start else "{}")
            if parsed.get("reply"):
                clue_id = str(parsed.get("revealed_clue_id") or "")
                if clue_id not in valid_clue_ids or template.is_real_character:
                    clue_id = ""
                return {
                    "reply": str(parsed["reply"]).strip(),
                    "choices": [str(c) for c in (parsed.get("choices") or [])][:3],
                    "pressure_spike": bool(parsed.get("pressure_spike", not template.is_real_character)),
                    # The scripted stage's clue is the floor: every real exchange at that stage
                    # surfaces it, so Awareness can grow even when the model names none.
                    "revealed_clue_id": clue_id or stage_clue,
                }
        except Exception:
            logger.warning("Gemini case dialogue failed; using fallback", exc_info=True)

    # 2. Secondary Engine: OpenRouter (if configured)
    or_key = getattr(settings, "OPENROUTER_API_KEY", "").strip()
    if or_key and not or_key.startswith("demo_"):
        try:
            messages = [{"role": "system", "content": sys_prompt}, *conversation_history[-8:]]
            messages.append({"role": "user", "content": player_input})
            with httpx.Client(timeout=6.0) as client:
                resp = client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {or_key}", "Content-Type": "application/json"},
                    json={
                        "model": settings.OPENROUTER_MODEL,
                        "messages": messages,
                        "response_format": {"type": "json_object"},
                    },
                )
                if resp.status_code == 200:
                    parsed = json.loads(resp.json()["choices"][0]["message"]["content"])
                    if parsed.get("reply"):
                        return {
                            "reply": str(parsed["reply"]),
                            "choices": list(parsed.get("choices") or [])[:3],
                            "pressure_spike": bool(parsed.get("pressure_spike", not template.is_real_character)),
                            "revealed_clue_id": (
                                str(parsed.get("revealed_clue_id") or "")
                                if str(parsed.get("revealed_clue_id") or "") in valid_clue_ids
                                else ""
                            ) or stage_clue,
                        }
        except Exception:
            pass

    # 3. Built-in Context-Aware Multi-Stage & Keyword-Responsive Engine (Zero Latency, Offline-Ready)
    if stages and stage_index < len(stages):
        st = stages[stage_index]
        reply = st.get("reply_real") if template.is_real_character else st.get("reply_fake")
        next_st = stages[min(stage_index + 1, len(stages) - 1)]
        choices = next_st.get("choices", st.get("choices", []))
        clue_id = "" if template.is_real_character else st.get("reveals_clue_id", "")
        pressure = bool(st.get("pressure_spike", not template.is_real_character))
        return {
            "reply": reply or st.get("incoming", ""),
            "choices": choices,
            "pressure_spike": pressure,
            "revealed_clue_id": clue_id,
        }

    # Context-aware dynamic responses for extended interrogation (20+ turns for Trollmaster!)
    low = player_input.lower()
    is_callback = any(w in low for w in ("qayta", "helpdesk", "перезвон", "call back", "switchboard", "rasmiy"))
    is_id_check = any(w in low for w in ("tiket", "id", "raqam", "тикет", "табель", "badge"))

    if template.is_real_character:
        real_bank = {
            "uz": "Bemalol rasmiy ichki tarmoq orqali tekshiring — men hech qanday parol so'ramayman va kutib turaman.",
            "ru": "Спокойно перепроверьте заявку по внутренней линии — никаких кодов от вас не требуется.",
            "en": "Take your time verifying through the internal desk — I never need your password or OTP.",
        }
        reply_txt = real_bank.get(lang, real_bank["uz"])
    elif is_callback:
        cb_bank = {
            "uz": "Liniyani uzmang! Qayta tersangiz hisob avtomatik muzlaydi va jarima sizga yoziladi!",
            "ru": "Не кладите трубку! При сбросе линии шлюз заблокирует счет под вашу ответственность!",
            "en": "Do not hang up! Dropping this line triggers an automatic freeze under your name!",
        }
        reply_txt = cb_bank.get(lang, cb_bank["uz"])
    elif is_id_check:
        id_bank = {
            "uz": f"Maxsus protokol #{stage_index + 410}! Yopiq reestrda ko'rinmaydi, tezroq tasdiqlang!",
            "ru": f"Закрытый протокол #{stage_index + 410}! В общей базе он скрыт, подтверждайте срочно!",
            "en": f"Classified protocol #{stage_index + 410}! Not visible in standard queue — confirm now!",
        }
        reply_txt = id_bank.get(lang, id_bank["uz"])
    elif profile.reputation >= 71:
        # against high-reputation players the fraudster comes prepared and
        # targets their weakest stat (works offline too, not only with an LLM).
        stats = {
            "awareness": profile.awareness,
            "intuition": profile.intuition,
            "speed": profile.speed,
            "resilience": profile.resilience,
        }
        weakest = min(stats, key=stats.get)
        reply_txt = ADAPTIVE_PRESSURE_LINES[weakest].get(lang, ADAPTIVE_PRESSURE_LINES[weakest]["uz"])
    else:
        esc_bank = {
            "uz": f"Vaqt tugayapti (#{stage_index + 1})! Hoziroq tasdiqlamasangiz barcha operatsiyalar to'xtatiladi!",
            "ru": f"Время истекает (#{stage_index + 1})! Подтвердите немедленно, иначе доступ будет закрыт!",
            "en": f"Seconds left (#{stage_index + 1})! Confirm right now or operations lock immediately!",
        }
        reply_txt = esc_bank.get(lang, esc_bank["uz"])

    loop_choices = {
        "uz": [
            "Tiket raqamini yozma yuboring",
            "Rasmiy liniyadan o'zim teraman",
            "Kodni bermayman",
        ],
        "ru": [
            "Пришлите номер тикета письменно",
            "Перезвоню по официальному номеру",
            "Код называть не буду",
        ],
        "en": [
            "Send written ticket ID",
            "Calling official directory",
            "Refusing code request",
        ],
    }
    return {
        "reply": reply_txt,
        "choices": loop_choices.get(lang, loop_choices["uz"]),
        "pressure_spike": not template.is_real_character,
        "revealed_clue_id": "",
    }
