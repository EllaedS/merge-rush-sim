# ============================================================
# PARAMÈTRES AJUSTABLES — modifier ici pour les tests en live
# ============================================================

SIMULATION_DAYS = 30

# Coûts en Tokens par upgrade (Rare = 4x Uncommon comme indiqué dans le brief)
TIER_COSTS = {
    "Common":   5,
    "Uncommon": 20,
    "Rare":     80,   # 4x Uncommon
    "Epic":     200,  # hypothèse : ~2.5x Rare
}

# Calendrier Shards : jours où un item Shard-complet devient disponible
# (chaque entrée = 1 item débloqué ce jour-là)
# Calibration cible : Average ~2 items en queue à J14, tokens ~0.75x du coût Rare
# Shards "généreux" sur Common/Uncommon comme indiqué dans le brief
SHARD_SCHEDULE = {
    "Common":   [1, 3, 5, 7, 9],           # 5 items (cadence rapide)
    "Uncommon": [4, 8, 12, 16, 20],        # 5 items
    "Rare":     [8, 12, 16, 20, 24],       # 5 items (plus nombreux que prévu)
    "Epic":     [13, 18, 23, 28],          # 4 items
}

# Earn journalier par profil joueur
# grant + niveaux*tok_par_niveau + rewarded_ads
PLAYER_EARN = {
    "Casual":  {"grant": 5, "levels": 2, "tok_per_level": 1.0, "ads": 1},  # = 8/jour
    "Average": {"grant": 8, "levels": 4, "tok_per_level": 1.5, "ads": 2},  # = 16/jour
    "Engaged": {"grant": 12, "levels": 7, "tok_per_level": 2.0, "ads": 3}, # = 29/jour
}

# Seuil de frustration : queue depth >= ce seuil → "mur frustrant"
# En dessous : "tension saine"
FRUSTRATION_THRESHOLD = 3

# ── Scénario A : Session-scaled earn rate ──────────────────
# Earn augmente de +BONUS_PER_LEVEL par niveau au-dessus du SEUIL, jusqu'au PLAFOND
SCENARIO_A = {
    "bonus_per_extra_level": 0.5,
    "level_threshold": 3,
    "daily_ceiling": 35,
}

# ── Scénario B : Adoucir le saut Rare ─────────────────────
SCENARIO_B = {
    "rare_discount": 0.25,  # -25% sur le coût Rare
}
