"""
Cactus companion AI levels. The pet gets smarter as the player's Reputation grows:
each level unlocks more abilities, a bigger daily message budget and a stronger model.
Models can be overridden per level with PET_MODEL_L1..PET_MODEL_L4.
"""
import os

ABILITY_CHAT = "chat"  # talk about scams and digital safety
ABILITY_CHECK = "check"  # paste a suspicious message and get a verdict
ABILITY_IMAGE = "image"  # send a screenshot for the same check
ABILITY_COACH = "coach"  # knows the player's stats and gives personal advice
ABILITY_VOICE = "voice"  # replies can be read aloud

LEVELS = [
    {"level": 0, "min_rep": 0, "model": "", "model_label": "", "daily_limit": 0, "abilities": []},
    {
        "level": 1,
        "min_rep": 21,
        "model": "gemini-3.5-flash-lite",
        "model_label": "Gemini Flash-Lite",
        "daily_limit": 15,
        "abilities": [ABILITY_CHAT],
    },
    {
        "level": 2,
        "min_rep": 41,
        "model": "gemini-3.8-flash",
        "model_label": "Gemini Flash",
        "daily_limit": 40,
        "abilities": [ABILITY_CHAT, ABILITY_CHECK],
    },
    {
        "level": 3,
        "min_rep": 71,
        "model": "gemini-3.8-flash",
        "model_label": "Gemini Flash",
        "daily_limit": 80,
        "abilities": [ABILITY_CHAT, ABILITY_CHECK, ABILITY_IMAGE, ABILITY_COACH],
    },
    {
        "level": 4,
        "min_rep": 91,
        "model": "gemini-pro-latest",
        "model_label": "Gemini Pro",
        "daily_limit": 150,
        "abilities": [ABILITY_CHAT, ABILITY_CHECK, ABILITY_IMAGE, ABILITY_COACH, ABILITY_VOICE],
    },
]


def level_for(reputation: int, hall_of_fame: bool = False) -> dict:
    if hall_of_fame:
        current = LEVELS[-1]
    else:
        current = LEVELS[0]
        for lvl in LEVELS:
            if reputation >= lvl["min_rep"]:
                current = lvl
    model = os.getenv(f"PET_MODEL_L{current['level']}", current["model"]) if current["level"] else ""
    return {**current, "model": model}


def next_level(level: int) -> dict | None:
    return LEVELS[level + 1] if level + 1 < len(LEVELS) else None


def public_levels() -> list[dict]:
    """Level table for the app (no model ids)."""
    return [
        {k: v for k, v in lvl.items() if k != "model"}
        for lvl in LEVELS
    ]
