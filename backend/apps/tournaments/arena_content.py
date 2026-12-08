"""Arena helpers: picking a case, statements, check results and suspects' replies."""
import random

from .arena_cases import ARENA_CASES, FRAUDSTER_REPLIES, INNOCENT_REPLIES

MAFIA_CASES = ARENA_CASES

SYSTEM_LINES = {
    "room_created": {
        "uz": "Stol {code} ochildi. Kodni jamoaga yuboring yoki o'yinni boshlang.",
        "ru": "Стол {code} открыт. Отправьте код коллегам или начните игру.",
        "en": "Table {code} is open. Share the code or start the round.",
    },
    "match_started": {
        "uz": "Ish ochildi. Ko'rsatmalarni o'qing: kim e'londa aytilmagan tafsilotni biladi? Savol bering, bitta tekshiruvdan foydalaning va ovoz bering.",
        "ru": "Дело открыто. Читайте показания: кто знает деталь, которую не объявляли? Задавайте вопросы, используйте одну проверку и голосуйте.",
        "en": "Case opened. Read the statements: who knows a detail that was never announced? Ask questions, use your one check, then vote.",
    },
    "inspect_clean": {
        "uz": "Tekshiruv: {target} ning jurnallari ko'rsatmasiga mos keladi.",
        "ru": "Проверка: журналы {target} совпадают с его показаниями.",
        "en": "Check: {target}'s logs match their statement.",
    },

    "question_asked": {
        "uz": "{asker} {target} dan so'radi: hodisa paytida qayerda bo'lganingizni nima tasdiqlaydi?",
        "ru": "{asker} спрашивает {target}: что подтвердит, где вы были во время инцидента?",
        "en": "{asker} asks {target}: what proves where you were during the incident?",
    },
}


def pick_case(seed_str: str = "", exclude: tuple[str, ...] = ()) -> dict:
    """The case with this code, or a random one the player has not seen in recent games."""
    if seed_str:
        for c in MAFIA_CASES:
            if c["code"] == seed_str:
                return c
    fresh = [c for c in MAFIA_CASES if c["code"] not in exclude]
    return random.choice(fresh or MAFIA_CASES)


def case_evidence(case: dict, lang: str, target: str) -> str:
    """What a check on the culprit shows."""
    return case["evidence"].get(lang, case["evidence"]["en"]).format(target=target)


def system_line(key: str, lang: str, **fmt) -> str:
    texts = SYSTEM_LINES[key]
    return texts.get(lang, texts["en"]).format(**fmt)


def build_alibi_for_participant(case: dict, index: int, is_fraudster: bool, lang: str) -> str:
    if is_fraudster:
        pool = case["fraudster_alibis"]
        entry = pool[index % len(pool)]
    else:
        pool = case["innocent_alibis"]
        entry = pool[index % len(pool)]
    return entry.get(lang, entry["en"])


def cross_examine_reply(
    *,
    target_name: str,
    is_fraudster: bool,
    other_name: str,
    lang: str,
    used: set[str] | frozenset = frozenset(),
) -> str:
    """A suspect's answer; skips lines already said in this game while new ones remain."""
    pool = FRAUDSTER_REPLIES if is_fraudster else INNOCENT_REPLIES
    lines = [e.get(lang, e["en"]).format(other=other_name) for e in pool]
    fresh = [line for line in lines if line not in used]
    return random.choice(fresh or lines)
