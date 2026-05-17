"""Graphiques de la simulation Token Economy — Merge Rush."""

import csv
import os

try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

PLAYER_COLORS = {"Casual": "#2E75B6", "Average": "#70AD47", "Engaged": "#ED7D31"}
SCENARIO_STYLES = {"baseline": "-", "A": "--", "B": ":"}
SCENARIO_LABELS = {"baseline": "Base", "A": "Scén. A (earn+)", "B": "Scén. B (Rare -25%)"}


def _filter(rows, player=None, scenario=None):
    return [
        r for r in rows
        if (player is None or r["player"] == player)
        and (scenario is None or r["scenario"] == scenario)
    ]


def plot_queue_by_player(rows, out_dir):
    """Queue depth totale sur 30 jours, par profil, baseline uniquement."""
    if not HAS_MPL:
        return
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.axhline(y=3, color="red", linewidth=1, linestyle="--", alpha=0.6, label="Seuil frustration (3)")

    for player, color in PLAYER_COLORS.items():
        data = sorted(_filter(rows, player=player, scenario="baseline"), key=lambda r: r["day"])
        days = [r["day"] for r in data]
        queues = [r["total_queue"] for r in data]
        ax.plot(days, queues, color=color, linewidth=2, label=player)
        # Marquer les premiers jours de frustration
        for r in data:
            if r["frustrated"]:
                ax.axvline(x=r["day"], color=color, linewidth=0.5, alpha=0.25)
                break

    ax.set_xlabel("Jour")
    ax.set_ylabel("Items en attente (queue)")
    ax.set_title("Queue depth totale — 3 profils, scénario de base")
    ax.legend()
    ax.set_xlim(1, 30)
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "queue_baseline.png"), dpi=130)
    plt.close(fig)


def plot_scenarios_comparison(rows, out_dir):
    """Queue depth par scénario pour chaque profil — 3 sous-graphiques."""
    if not HAS_MPL:
        return
    fig, axes = plt.subplots(1, 3, figsize=(15, 5), sharey=True)

    for ax, player in zip(axes, ["Casual", "Average", "Engaged"]):
        ax.axhline(y=3, color="red", linewidth=1, linestyle="--", alpha=0.5)
        for scenario, ls in SCENARIO_STYLES.items():
            data = sorted(_filter(rows, player=player, scenario=scenario), key=lambda r: r["day"])
            days = [r["day"] for r in data]
            queues = [r["total_queue"] for r in data]
            ax.plot(days, queues, color=PLAYER_COLORS[player], linestyle=ls,
                    linewidth=2, label=SCENARIO_LABELS[scenario])
        ax.set_title(player)
        ax.set_xlabel("Jour")
        ax.set_xlim(1, 30)
        ax.set_ylim(bottom=0)
        ax.grid(axis="y", alpha=0.3)
        ax.legend(fontsize=8)

    axes[0].set_ylabel("Items en attente (queue)")
    fig.suptitle("Queue depth — comparaison baseline / Scénario A / Scénario B", fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "queue_scenarios.png"), dpi=130)
    plt.close(fig)


def plot_balance_over_time(rows, out_dir):
    """Solde de tokens sur 30 jours, scénario de base, pour voir l'épuisement."""
    if not HAS_MPL:
        return
    fig, ax = plt.subplots(figsize=(10, 5))

    for player, color in PLAYER_COLORS.items():
        data = sorted(_filter(rows, player=player, scenario="baseline"), key=lambda r: r["day"])
        days = [r["day"] for r in data]
        balances = [r["balance"] for r in data]
        ax.plot(days, balances, color=color, linewidth=2, label=player)

    ax.set_xlabel("Jour")
    ax.set_ylabel("Balance de tokens")
    ax.set_title("Solde tokens sur 30 jours — scénario de base")
    ax.legend()
    ax.set_xlim(1, 30)
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "balance_baseline.png"), dpi=130)
    plt.close(fig)


def save_csv(rows, out_dir):
    path = os.path.join(out_dir, "simulation_results.csv")
    fieldnames = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path
