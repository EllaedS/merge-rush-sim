"""Moteur de simulation de l'économie Upgrade Tokens — Merge Rush."""

from config import (
    SIMULATION_DAYS, TIER_COSTS, SHARD_SCHEDULE, PLAYER_EARN,
    FRUSTRATION_THRESHOLD, SCENARIO_A, SCENARIO_B,
)

TIERS = ["Common", "Uncommon", "Rare", "Epic"]


def _daily_earn(player: str, costs_override: dict | None = None, scenario: str = "baseline") -> float:
    p = PLAYER_EARN[player]
    earn = p["grant"] + p["levels"] * p["tok_per_level"] + p["ads"]

    if scenario == "A":
        extra = max(0, p["levels"] - SCENARIO_A["level_threshold"])
        earn = min(earn + extra * SCENARIO_A["bonus_per_extra_level"], SCENARIO_A["daily_ceiling"])

    return earn


def _tier_costs(scenario: str) -> dict:
    costs = dict(TIER_COSTS)
    if scenario == "B":
        costs["Rare"] = round(costs["Rare"] * (1 - SCENARIO_B["rare_discount"]))
    return costs


def run(player: str, scenario: str = "baseline") -> list[dict]:
    """Simule 30 jours pour un profil joueur et un scénario donné."""
    earn = _daily_earn(player, scenario=scenario)
    costs = _tier_costs(scenario)

    balance = 0.0
    queue = {t: 0 for t in TIERS}
    completed = {t: 0 for t in TIERS}
    rows = []

    for day in range(1, SIMULATION_DAYS + 1):
        balance += earn

        # Nouveaux items Shard-complets ce jour
        for tier in TIERS:
            if day in SHARD_SCHEDULE.get(tier, []):
                queue[tier] += 1

        # Upgrades : tier le moins cher en premier
        spent = 0.0
        for tier in TIERS:
            cost = costs[tier]
            while queue[tier] > 0 and balance >= cost:
                balance -= cost
                spent += cost
                queue[tier] -= 1
                completed[tier] += 1

        total_queue = sum(queue.values())
        frustrated = total_queue >= FRUSTRATION_THRESHOLD

        rows.append({
            "day": day,
            "player": player,
            "scenario": scenario,
            "earn_per_day": earn,
            "balance": round(balance),
            "spent_today": round(spent),
            "queue_common": queue["Common"],
            "queue_uncommon": queue["Uncommon"],
            "queue_rare": queue["Rare"],
            "queue_epic": queue["Epic"],
            "total_queue": total_queue,
            "done_common": completed["Common"],
            "done_uncommon": completed["Uncommon"],
            "done_rare": completed["Rare"],
            "done_epic": completed["Epic"],
            "total_done": sum(completed.values()),
            "frustrated": frustrated,
        })

    return rows


def run_all() -> list[dict]:
    """Lance toutes les combinaisons profil × scénario."""
    results = []
    for player in PLAYER_EARN:
        for scenario in ("baseline", "A", "B"):
            results.extend(run(player, scenario))
    return results
