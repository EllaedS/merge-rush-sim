"""Merge Rush — Token Economy Simulator (Streamlit)"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

st.set_page_config(page_title="Merge Rush — Token Economy", layout="wide")

# ── Constantes de mise en forme ─────────────────────────────
PLAYER_COLORS = {"Casual": "#2E75B6", "Average": "#70AD47", "Engaged": "#ED7D31"}
SCENARIO_STYLES = {"baseline": "-", "A": "--", "B": ":"}
SCENARIO_LABELS = {"baseline": "Baseline", "A": "Scenario A", "B": "Scenario B"}
TIERS = ["Common", "Uncommon", "Rare", "Epic"]


# ── Moteur de simulation (inline pour Streamlit Cloud) ──────
def _daily_earn(levels, grant, tok_per_level, ads, scenario, bonus_per_extra, lvl_threshold, ceiling):
    earn = grant + levels * tok_per_level + ads
    if scenario == "A":
        extra = max(0, levels - lvl_threshold)
        earn = min(earn + extra * bonus_per_extra, ceiling)
    return earn


def simulate(player_name, levels, grant, tok_per_level, ads, costs, shard_schedule,
             frustration_threshold, scenario, bonus_per_extra, lvl_threshold, ceiling):
    earn = _daily_earn(levels, grant, tok_per_level, ads, scenario, bonus_per_extra, lvl_threshold, ceiling)
    balance = 0.0
    queue = {t: 0 for t in TIERS}
    completed = {t: 0 for t in TIERS}
    rows = []

    for day in range(1, 31):
        balance += earn
        for tier in TIERS:
            if day in shard_schedule.get(tier, []):
                queue[tier] += 1
        spent = 0.0
        for tier in TIERS:
            cost = costs[tier]
            while queue[tier] > 0 and balance >= cost:
                balance -= cost
                spent += cost
                queue[tier] -= 1
                completed[tier] += 1

        total_queue = sum(queue.values())
        rows.append({
            "day": day,
            "player": player_name,
            "scenario": scenario,
            "earn": earn,
            "balance": round(balance),
            "total_queue": total_queue,
            "queue_common": queue["Common"],
            "queue_uncommon": queue["Uncommon"],
            "queue_rare": queue["Rare"],
            "queue_epic": queue["Epic"],
            "done_common": completed["Common"],
            "done_uncommon": completed["Uncommon"],
            "done_rare": completed["Rare"],
            "done_epic": completed["Epic"],
            "total_done": sum(completed.values()),
            "frustrated": total_queue >= frustration_threshold,
        })
    return rows


def run_all(players, costs, shard_schedule, frustration_threshold,
            bonus_per_extra, lvl_threshold, ceiling):
    rows = []
    for pname, p in players.items():
        for scenario in ("baseline", "A", "B"):
            rows.extend(simulate(
                pname, p["levels"], p["grant"], p["tok_per_level"], p["ads"],
                costs, shard_schedule, frustration_threshold, scenario,
                bonus_per_extra, lvl_threshold, ceiling,
            ))
    return pd.DataFrame(rows)


# ── Graphiques ───────────────────────────────────────────────
def fig_queue_baseline(df, threshold):
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.axhline(y=threshold, color="red", linewidth=1.2, linestyle="--", alpha=0.7, label=f"Seuil frustration ({threshold})")
    for player, color in PLAYER_COLORS.items():
        d = df[(df.player == player) & (df.scenario == "baseline")].sort_values("day")
        ax.plot(d.day, d.total_queue, color=color, linewidth=2, label=player)
        first_wall = d[d.frustrated]["day"].min()
        if not pd.isna(first_wall):
            ax.axvline(x=first_wall, color=color, linewidth=0.8, linestyle=":", alpha=0.5)
    ax.set(xlabel="Jour", ylabel="Items en attente", title="Queue depth — Baseline")
    ax.set_xlim(1, 30); ax.set_ylim(bottom=0); ax.legend(); ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


def fig_queue_scenarios(df, threshold, player):
    fig, ax = plt.subplots(figsize=(9, 4))
    color = PLAYER_COLORS[player]
    ax.axhline(y=threshold, color="red", linewidth=1.2, linestyle="--", alpha=0.7, label=f"Seuil frustration ({threshold})")
    for scenario, ls in SCENARIO_STYLES.items():
        d = df[(df.player == player) & (df.scenario == scenario)].sort_values("day")
        ax.plot(d.day, d.total_queue, color=color, linestyle=ls, linewidth=2, label=SCENARIO_LABELS[scenario])
    ax.set(xlabel="Jour", ylabel="Items en attente", title=f"Queue depth — {player}")
    ax.set_xlim(1, 30); ax.set_ylim(bottom=0); ax.legend(); ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


def fig_balance(df):
    fig, ax = plt.subplots(figsize=(9, 4))
    for player, color in PLAYER_COLORS.items():
        d = df[(df.player == player) & (df.scenario == "baseline")].sort_values("day")
        ax.plot(d.day, d.balance, color=color, linewidth=2, label=player)
    ax.set(xlabel="Jour", ylabel="Tokens", title="Solde tokens — Baseline")
    ax.set_xlim(1, 30); ax.set_ylim(bottom=0); ax.legend(); ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


def fig_queue_detail(df, player, scenario):
    fig, ax = plt.subplots(figsize=(9, 4))
    d = df[(df.player == player) & (df.scenario == scenario)].sort_values("day")
    tier_cols = {"Common": "#4472C4", "Uncommon": "#70AD47", "Rare": "#FF0000", "Epic": "#7030A0"}
    bottom = [0] * len(d)
    for tier, col in tier_cols.items():
        vals = d[f"queue_{tier.lower()}"].tolist()
        ax.bar(d.day, vals, bottom=bottom, color=col, alpha=0.8, label=tier, width=0.8)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set(xlabel="Jour", ylabel="Items en attente", title=f"Detail queue par tier — {player} / {scenario}")
    ax.set_xlim(0.5, 30.5); ax.set_ylim(bottom=0); ax.legend(); ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


# ── Interface Streamlit ──────────────────────────────────────
st.title("Merge Rush — Token Economy Simulator")
st.caption("Q4 pre-work : simulation de l'economie Upgrade Tokens sur 30 jours")

# SIDEBAR
with st.sidebar:
    st.header("Parametres")

    st.subheader("Couts par upgrade")
    cost_common   = st.number_input("Common",   value=5,   step=1)
    cost_uncommon = st.number_input("Uncommon", value=20,  step=5)
    cost_rare     = st.number_input("Rare",     value=80,  step=10, help="4x Uncommon par design")
    cost_epic     = st.number_input("Epic",     value=200, step=20)
    costs = {"Common": cost_common, "Uncommon": cost_uncommon, "Rare": cost_rare, "Epic": cost_epic}

    st.subheader("Earn journalier par profil")
    with st.expander("Casual"):
        cas_grant  = st.number_input("Grant",         value=5,   step=1, key="cas_grant")
        cas_lvl    = st.number_input("Niveaux/jour",  value=2,   step=1, key="cas_lvl")
        cas_tok    = st.number_input("Tok/niveau",    value=1.0, step=0.5, key="cas_tok")
        cas_ads    = st.number_input("Ads tokens",    value=1,   step=1, key="cas_ads")
    with st.expander("Average"):
        avg_grant  = st.number_input("Grant",         value=8,   step=1, key="avg_grant")
        avg_lvl    = st.number_input("Niveaux/jour",  value=4,   step=1, key="avg_lvl")
        avg_tok    = st.number_input("Tok/niveau",    value=1.5, step=0.5, key="avg_tok")
        avg_ads    = st.number_input("Ads tokens",    value=2,   step=1, key="avg_ads")
    with st.expander("Engaged"):
        eng_grant  = st.number_input("Grant",         value=12,  step=1, key="eng_grant")
        eng_lvl    = st.number_input("Niveaux/jour",  value=7,   step=1, key="eng_lvl")
        eng_tok    = st.number_input("Tok/niveau",    value=2.0, step=0.5, key="eng_tok")
        eng_ads    = st.number_input("Ads tokens",    value=3,   step=1, key="eng_ads")

    players = {
        "Casual":  {"grant": cas_grant, "levels": cas_lvl, "tok_per_level": cas_tok, "ads": cas_ads},
        "Average": {"grant": avg_grant, "levels": avg_lvl, "tok_per_level": avg_tok, "ads": avg_ads},
        "Engaged": {"grant": eng_grant, "levels": eng_lvl, "tok_per_level": eng_tok, "ads": eng_ads},
    }

    st.subheader("Seuil de frustration")
    frustration_threshold = st.slider("Queue >= X items = mur", 1, 6, 3)

    st.subheader("Scenario A — earn session-scaled")
    bonus_per_extra = st.number_input("Bonus tok/niveau au-dela du seuil", value=0.5, step=0.5)
    lvl_threshold   = st.number_input("Seuil niveaux/jour", value=3, step=1)
    ceiling         = st.number_input("Plafond earn journalier", value=35, step=5)

    st.subheader("Scenario B — Rare discount")
    rare_discount = st.slider("Reduction cout Rare (%)", 0, 50, 25)
    costs_b = dict(costs)
    costs_b["Rare"] = int(costs["Rare"] * (1 - rare_discount / 100))
    st.caption(f"Rare : {costs['Rare']} -> {costs_b['Rare']} tokens")

    st.subheader("Calendrier Shards")
    st.caption("Jours ou un item devient Shard-complet")
    shard_text = {
        "Common":   st.text_input("Common",   value="1,3,5,7,9"),
        "Uncommon": st.text_input("Uncommon", value="4,8,12,16,20"),
        "Rare":     st.text_input("Rare",     value="8,12,16,20,24"),
        "Epic":     st.text_input("Epic",     value="13,18,23,28"),
    }

    def parse_days(s):
        try:
            return [int(x.strip()) for x in s.split(",") if x.strip()]
        except Exception:
            return []

    shard_schedule = {tier: parse_days(val) for tier, val in shard_text.items()}
    n_items = sum(len(v) for v in shard_schedule.values())
    st.caption(f"Total : {n_items} items sur 30 jours")


# ── Lancer la simulation ─────────────────────────────────────
df_base = run_all(players, costs, shard_schedule, frustration_threshold,
                  bonus_per_extra, lvl_threshold, ceiling)

# Override costs for scenario B
df_b = run_all(players, costs_b, shard_schedule, frustration_threshold,
               bonus_per_extra, lvl_threshold, ceiling)
df_b = df_b[df_b.scenario == "B"]
df = pd.concat([df_base[df_base.scenario != "B"], df_b], ignore_index=True)


# ── KPI Cards ───────────────────────────────────────────────
st.subheader("Snapshot J14 — Baseline")
cols = st.columns(3)
for col, player in zip(cols, ["Casual", "Average", "Engaged"]):
    row = df[(df.player == player) & (df.scenario == "baseline") & (df.day == 14)].iloc[0]
    first_wall = df[(df.player == player) & (df.scenario == "baseline") & df.frustrated]["day"].min()
    wall_label = f"Mur : J{int(first_wall)}" if not pd.isna(first_wall) else "Pas de mur"
    delta_color = "inverse" if row.frustrated else "normal"
    with col:
        st.metric(
            label=player,
            value=f"{int(row.total_queue)} items en queue",
            delta=wall_label,
            delta_color=delta_color,
        )
        st.caption(f"Balance : {int(row.balance)} tok | Earn : {row.earn:.1f}/j")
        detail = f"C={int(row.queue_common)}  U={int(row.queue_uncommon)}  R={int(row.queue_rare)}  E={int(row.queue_epic)}"
        st.caption(detail)


# ── Graphiques principaux ────────────────────────────────────
st.subheader("Queue depth sur 30 jours")
tab1, tab2, tab3 = st.tabs(["Comparaison profils (baseline)", "Comparaison scenarios", "Solde tokens"])

with tab1:
    st.pyplot(fig_queue_baseline(df, frustration_threshold))

with tab2:
    chosen_player = st.radio("Profil", ["Casual", "Average", "Engaged"], horizontal=True, key="scen_player")
    st.pyplot(fig_queue_scenarios(df, frustration_threshold, chosen_player))

with tab3:
    st.pyplot(fig_balance(df))


# ── Detail queue par tier ────────────────────────────────────
st.subheader("Detail queue par tier")
col_p, col_s = st.columns(2)
with col_p:
    detail_player = st.selectbox("Profil", ["Casual", "Average", "Engaged"])
with col_s:
    detail_scenario = st.selectbox("Scenario", ["baseline", "A", "B"])
st.pyplot(fig_queue_detail(df, detail_player, detail_scenario))


# ── Tableau recap scenarios ──────────────────────────────────
st.subheader("Tableau comparatif — Premier jour de mur et upgrades J30")
recap = []
for player in ["Casual", "Average", "Engaged"]:
    earn_day = df[(df.player == player) & (df.scenario == "baseline") & (df.day == 1)]["earn"].iloc[0]
    for scenario in ["baseline", "A", "B"]:
        sub = df[(df.player == player) & (df.scenario == scenario)]
        first_wall = sub[sub.frustrated]["day"].min()
        r30 = sub[sub.day == 30].iloc[0]
        recap.append({
            "Profil": player,
            "Scenario": SCENARIO_LABELS[scenario],
            "Earn/j": f"{sub.iloc[0]['earn']:.1f}",
            "Premier mur": f"J{int(first_wall)}" if not pd.isna(first_wall) else "jamais",
            "J30 upgrades": int(r30.total_done),
            "J30 C": int(r30.done_common),
            "J30 U": int(r30.done_uncommon),
            "J30 R": int(r30.done_rare),
            "J30 E": int(r30.done_epic),
            "J30 balance": int(r30.balance),
        })

st.dataframe(pd.DataFrame(recap), use_container_width=True, hide_index=True)


# ── Recommandation dynamique ─────────────────────────────────
def _wall(player, scenario):
    sub = df[(df.player == player) & (df.scenario == scenario)]
    v = sub[sub.frustrated]["day"].min()
    return int(v) if not pd.isna(v) else None

def _done_rare(player, scenario):
    return int(df[(df.player == player) & (df.scenario == scenario) & (df.day == 30)].iloc[0]["done_rare"])

def _done_epic(player, scenario):
    return int(df[(df.player == player) & (df.scenario == scenario) & (df.day == 30)].iloc[0]["done_epic"])

walls_base = {p: _wall(p, "baseline") for p in ["Casual", "Average", "Engaged"]}
walls_A    = {p: _wall(p, "A")        for p in ["Casual", "Average", "Engaged"]}
walls_B    = {p: _wall(p, "B")        for p in ["Casual", "Average", "Engaged"]}

def _fmt(w): return f"J{w}" if w else "jamais"

# Gains des scenarios par profil
def _gain_label(base, scen):
    if base is None and scen is None:
        return "aucun effet (pas de mur)"
    if base is None:
        return "cree un mur"
    if scen is None:
        return f"supprime le mur (etait {_fmt(base)})"
    diff = scen - base
    if diff > 0:
        return f"repousse le mur de {diff}j ({_fmt(base)} -> {_fmt(scen)})"
    if diff == 0:
        return "aucun effet"
    return f"avance le mur de {abs(diff)}j"

# Tension Epic avec Scenario B
epic_base = {p: _done_epic(p, "baseline") for p in ["Casual", "Average", "Engaged"]}
epic_B    = {p: _done_epic(p, "B")        for p in ["Casual", "Average", "Engaged"]}
epic_increase = sum(epic_B[p] - epic_base[p] for p in ["Casual", "Average", "Engaged"])

# Quelle action recommander en premier
players_frustrated = [p for p, w in walls_base.items() if w is not None]
b_better_than_a = sum(
    (walls_B[p] or 31) - (walls_A[p] or 31) for p in players_frustrated
) > 0

with st.expander("Recommandation equipe design", expanded=True):
    st.markdown("#### Diagnostic")
    frustrated_str = ", ".join(players_frustrated) if players_frustrated else "aucun"
    if players_frustrated:
        details = "  \n".join(f"- **{p}** : mur a {_fmt(walls_base[p])}" for p in players_frustrated)
        st.markdown(f"Le mur de frustration (queue >= {frustration_threshold}) touche : **{frustrated_str}**\n\n{details}")
    else:
        st.success("Aucun profil n'atteint le seuil de frustration avec ces parametres.")

    st.markdown("#### Impact Scenario A (earn session-scaled)")
    for p in ["Casual", "Average", "Engaged"]:
        st.markdown(f"- **{p}** : {_gain_label(walls_base[p], walls_A[p])}")

    st.markdown("#### Impact Scenario B (Rare -{:.0f}%)".format(rare_discount))
    for p in ["Casual", "Average", "Engaged"]:
        st.markdown(f"- **{p}** : {_gain_label(walls_base[p], walls_B[p])}")
    if epic_increase > 0:
        st.caption(f"Scenario B genere {epic_increase} upgrade(s) Epic supplementaire(s) au total sur 30j — verifier que la tension Epic reste suffisante.")

    st.markdown("#### Recommandation")
    if not players_frustrated:
        st.info("Parametres actuels : pas de mur detecte. L'economie est en tension saine sur les 30 jours.")
    elif b_better_than_a:
        st.success(
            f"**Priorite : Scenario B** — repousse le mur plus efficacement que A pour les profils touches. "
            f"Simple a A/B tester (sticker price visible). "
            f"Suivre ensuite Scenario A pour les cohortes Engaged si le mur persiste apres J{walls_B.get('Engaged') or 30}."
        )
    else:
        st.success(
            f"**Priorite : Scenario A** — plus efficace que B sur ces parametres. "
            f"Attention au plafond earn ({ceiling} tok/j) pour ne pas sur-approvisionner les profils les plus actifs."
        )
    st.caption("KPIs a suivre en live test : taux d'upgrade Rare post-changement, retention D14 / D30.")

st.caption("Merge Rush — Economy Working Session | Q4 Pre-work")
