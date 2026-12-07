"""
Cactus energy economy.

Every AI answer costs energy; stronger models cost more. Energy comes back from solving
cases (+CASE_RECHARGE for a correct verdict, a little for a wrong one) and regenerates
slowly over time, up to a capacity that grows with the companion level.
"""
from datetime import timedelta

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from .models import CompanionState

# Capacity and hourly regeneration per companion level (index = level).
CAPACITY = [0, 60, 100, 150, 200]
REGEN_PER_HOUR = [0, 2, 3, 4, 6]
# Base cost of one answer per level (index = level): bigger model, bigger bill.
BASE_COST = [0, 3, 4, 5, 8]
EXTRA_COST = {"check": 2, "image": 6, "voice": 4}

CASE_RECHARGE = 15
WRONG_CASE_RECHARGE = 3


def capacity(level: int) -> int:
    return CAPACITY[max(0, min(level, len(CAPACITY) - 1))]


def message_cost(level: int, mode: str, voice: bool = False) -> int:
    lvl = max(0, min(level, len(BASE_COST) - 1))
    cost = BASE_COST[lvl] + EXTRA_COST.get(mode, 0)
    if voice:
        cost += EXTRA_COST["voice"]
    return cost


def _regen(state: CompanionState, level: int) -> bool:
    """Apply time-based regeneration. Returns True when the row changed."""
    now = timezone.now()
    cap = capacity(level)
    per_hour = REGEN_PER_HOUR[max(0, min(level, len(REGEN_PER_HOUR) - 1))]
    if state.energy >= cap or per_hour <= 0:
        # Full tank: keep the clock fresh so regeneration starts counting after the next spend.
        if (now - state.regen_at).total_seconds() > 60:
            state.regen_at = now
            return True
        return False
    hours = (now - state.regen_at).total_seconds() / 3600
    gained = int(hours * per_hour)
    if gained <= 0:
        return False
    state.energy = min(cap, state.energy + gained)
    # Keep the fractional remainder so partial hours are not lost.
    state.regen_at = state.regen_at + timedelta(hours=gained / per_hour)
    if state.energy >= cap:
        state.regen_at = now
    return True


def get_state(user, level: int) -> CompanionState:
    state, created = CompanionState.objects.get_or_create(
        user=user, defaults={"energy": capacity(max(level, 1))}
    )
    if not created and _regen(state, level):
        state.save(update_fields=["energy", "regen_at"])
    return state


def spend(user, level: int, cost: int) -> CompanionState | None:
    """Take `cost` energy atomically. Returns the state, or None when there is not enough."""
    with transaction.atomic():
        CompanionState.objects.get_or_create(user=user, defaults={"energy": capacity(max(level, 1))})
        state = CompanionState.objects.select_for_update().get(user=user)
        _regen(state, level)
        if state.energy < cost:
            state.save(update_fields=["energy", "regen_at"])
            return None
        state.energy -= cost
        state.save(update_fields=["energy", "regen_at"])
        return state


def refund(user, cost: int, level: int = 4) -> None:
    with transaction.atomic():
        state = CompanionState.objects.select_for_update().filter(user=user).first()
        if not state:
            return
        cap = capacity(max(level, 1))
        state.energy = min(cap, state.energy + cost)
        state.save(update_fields=["energy"])


def recharge(user, level: int, amount: int) -> int:
    """Add energy after a solved case (capped). Returns the new energy value."""
    with transaction.atomic():
        CompanionState.objects.get_or_create(user=user, defaults={"energy": capacity(max(level, 1))})
        state = CompanionState.objects.select_for_update().get(user=user)
        _regen(state, level)
        cap = capacity(max(level, 1))
        state.energy = min(cap, state.energy + amount)
        state.save(update_fields=["energy", "regen_at"])
        return state.energy


def public_state(state: CompanionState, level: int) -> dict:
    lvl = max(0, min(level, len(BASE_COST) - 1))
    return {
        "energy": state.energy,
        "energy_max": capacity(level),
        "energy_regen_per_hour": REGEN_PER_HOUR[lvl],
        "energy_costs": {
            "chat": message_cost(level, "chat"),
            "check": message_cost(level, "check"),
            "image": message_cost(level, "image"),
            "voice_extra": EXTRA_COST["voice"],
        },
        "case_recharge": CASE_RECHARGE,
    }
