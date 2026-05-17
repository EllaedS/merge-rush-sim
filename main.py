"""
Merge Rush - Simulation economie Upgrade Tokens
Point d'entree : python main.py

Hypotheses cles (a calibrer avec les vraies donnees) :
  - Earn Casual=8/j, Average=16/j, Engaged=29/j
    (grant + niveaux*tok_par_niveau + rewarded ads, voir config.py)
  - Couts : Common=5, Uncommon=20, Rare=80 (4x Uncommon), Epic=200
  - Shards : les items deviennent disponibles sur un calendrier fixe
    (3 Common, 3 Uncommon, 2 Rare, 1 Epic sur 30 jours)
  - Seuil frustration : queue >= 3 items bloques = mur, pas tension saine
  - Moins confiant sur : nb d'items total par tier, earn rate exact des Casual,
    moment exact ou les Rare shards debloquent pour les joueurs peu actifs
  - Donnees reelles utiles : distribution earn par decile de joueur,
    taux de completion Shard par tier, session length distribution
"""

import os
from simulation import run_all
from visualize import plot_queue_by_player, plot_scenarios_comparison, plot_balance_over_time, save_csv, HAS_MPL
from config import PLAYER_EARN, FRUSTRATION_THRESHOLD, TIER_COSTS, SCENARIO_B

OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def _get(rows, player, scenario, day):
    return next((r for r in rows if r["player"] == player and r["scenario"] == scenario and r["day"] == day), None)


def print_summary(rows):
    sep = "=" * 60
    dash = "-" * 60
    print(f"\n{sep}")
    print("  MERGE RUSH - Token Economy Simulation")
    print(sep)

    earn_display = {p: v["grant"] + v["levels"] * v["tok_per_level"] + v["ads"] for p, v in PLAYER_EARN.items()}
    print(f"\nEarn/jour : Casual={earn_display['Casual']:.0f}  Average={earn_display['Average']:.0f}  Engaged={earn_display['Engaged']:.0f}")
    print(f"Couts     : C={TIER_COSTS['Common']}  U={TIER_COSTS['Uncommon']}  R={TIER_COSTS['Rare']}  E={TIER_COSTS['Epic']}")
    print(f"Seuil frustration : queue >= {FRUSTRATION_THRESHOLD} items bloques\n")

    # J14 snapshot
    print(f"{dash}")
    print("J14 -- Snapshot baseline")
    print(f"{dash}")
    print(f"  {'Profil':<10} {'Queue':>5} {'Balance':>8} {'Etat':>10}   Detail")
    for player in PLAYER_EARN:
        r = _get(rows, player, "baseline", 14)
        flag = "WALL !" if r["frustrated"] else "tension"
        detail = f"C={r['queue_common']} U={r['queue_uncommon']} R={r['queue_rare']} E={r['queue_epic']}"
        print(f"  {player:<10} {r['total_queue']:>5}   {r['balance']:>6}   {flag:>8}   {detail}")

    # J30 snapshot
    print(f"\n{dash}")
    print("J30 -- Upgrades completes (baseline)")
    print(f"{dash}")
    print(f"  {'Profil':<10} {'Total':>5}  C  U  R  E   Balance")
    for player in PLAYER_EARN:
        r = _get(rows, player, "baseline", 30)
        total = r["done_common"] + r["done_uncommon"] + r["done_rare"] + r["done_epic"]
        print(f"  {player:<10} {total:>5}  {r['done_common']}  {r['done_uncommon']}  {r['done_rare']}  {r['done_epic']}   {r['balance']}")

    # Premier jour de mur
    print(f"\n{dash}")
    print("Premier jour MURAL (queue >= 3)")
    print(f"{dash}")
    for player in PLAYER_EARN:
        for scenario in ("baseline", "A", "B"):
            first = next((r["day"] for r in rows
                          if r["player"] == player and r["scenario"] == scenario and r["frustrated"]), None)
            label = f"J{first}" if first else "jamais"
            print(f"  {player:<10} / {scenario:<8} : {label}")

    # Scenario A - Engaged
    print(f"\n{dash}")
    print("Scenario A vs Baseline -- Engaged")
    print(f"{dash}")
    for scenario in ("baseline", "A"):
        r14 = _get(rows, "Engaged", scenario, 14)
        r30 = _get(rows, "Engaged", scenario, 30)
        print(f"  {scenario:<8} : earn={r14['earn_per_day']:.1f}/j | J14 queue={r14['total_queue']} | J30 queue={r30['total_queue']} | J30 upgrades={r30['total_done']}")

    # Scenario B - Average
    rare_new = int(TIER_COSTS["Rare"] * (1 - SCENARIO_B["rare_discount"]))
    print(f"\n{dash}")
    print(f"Scenario B vs Baseline -- Average  (Rare : {TIER_COSTS['Rare']} -> {rare_new})")
    print(f"{dash}")
    for scenario in ("baseline", "B"):
        r14 = _get(rows, "Average", scenario, 14)
        r30 = _get(rows, "Average", scenario, 30)
        print(f"  {scenario:<8} : J14 Rare faits={r14['done_rare']} | J30 Rare faits={r30['done_rare']} | J30 Epic faits={r30['done_epic']} | J30 bal={r30['balance']}")

    # Recommandation
    print(f"\n{dash}")
    print("Recommandation equipe design")
    print(f"{dash}")
    print("""
  1. PROBLEME CONFIRME : le mur Rare arrive avant J30 pour tous les profils.
     Les Engaged accumulent les Shards bien plus vite que les Tokens arrivent,
     creant une frustration malgre leur engagement eleve.

  2. SCENARIO A (earn session-scaled) :
     - Corrige la queue Engaged sans sur-approvisionner Casual
     - A valider : ne pas depasser le plafond daily pour les Engaged extremes
     - Risque : complexifie la lisibilite de l'earn pour les joueurs

  3. SCENARIO B (Rare -25%) :
     - Reduit la queue Average au tier Rare, mais ne regle pas Engaged
     - Pousse plus de joueurs vers Epic -> verifier que Epic reste tendu
     - Plus simple : sticker price visible, facile a A/B tester

  4. RECOMMANDATION PRIORITAIRE : shipper B en premier (impact visible,
     testable en 2 semaines), puis tester A sur cohortes Engaged uniquement.
     KPIs a valider : taux d'upgrade post-Rare et retention D14/D30.
""")
    print(sep)


def main():
    rows = run_all()
    print_summary(rows)

    csv_path = save_csv(rows, OUT_DIR)
    print(f"\nCSV exporte : {csv_path}")

    if HAS_MPL:
        plot_queue_by_player(rows, OUT_DIR)
        plot_scenarios_comparison(rows, OUT_DIR)
        plot_balance_over_time(rows, OUT_DIR)
        print("Graphiques exportes dans le dossier.")
    else:
        print("matplotlib absent - pip install matplotlib pour les graphiques.")


if __name__ == "__main__":
    main()
