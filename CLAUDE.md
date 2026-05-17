# Merge Rush — Simulateur d'économie

## Contexte du projet

Brief d'entretien Economy Product Lead pour le jeu mobile **Merge Rush** (merge-battle hybride-casual, soft launch Canada / Australie / Philippines, 180k installs sur 3 mois).

L'objectif est de construire un simulateur interactif de l'économie des Upgrade Tokens — ajustable en direct — pour répondre à la Question 4 du brief.

## Le jeu : mécanique économique

### Ressources
- **Coins** : accumulateur en niveau uniquement, ne persistent pas
- **Shards** : débloquent et collectent l'équipement — généreux par design, surtout aux tiers bas
- **Upgrade Tokens** : monnaie de rareté — c'est ici que vit la tension
- **Gems** : monnaie premium dure, achetable ou gagnée en petites quantités

### Tiers de rareté
`Common → Uncommon → Rare → Epic`

Le coût en Tokens scale fortement avec la rareté. Le passage Uncommon → Rare coûte environ **4x** plus cher.

## Métriques soft launch (référence)

| Métrique | Valeur |
|---|---|
| D1 Retention | 41% |
| D7 Retention | 18% |
| D30 Retention | 6% |
| D30 ARPU | $0.28 |
| IAP Conversion | 1.4% |
| Rewarded Ad Engagement | 48% |
| ARPPU | $19 |

### Observations clés
- À J14 : le joueur moyen a **3.1 items** avec Shards complets mais des Tokens pour seulement **0.8** d'entre eux
- Les rewarded ads rapportent **1 Token/pub, cap 3/jour** — les joueurs qui atteignent ce cap ont une meilleure D14 retention
- Le Token Bundle IAP convertit à **0.3%** (contre 2.1% pour le Starter Pack)
- Beaucoup de joueurs abandonnent l'écran d'upgrade dès le tier Rare

## Ce que le simulateur doit modéliser

### 3 profils joueurs sur 30 jours
- **Casual** : sessions courtes, peu fréquentes
- **Average** : joueur médian
- **Engaged** : sessions longues, quotidiennes, cap rewarded ads atteint

### Données à simuler par profil et par jour
1. **Token earn rate** : grant quotidien + bonus completion de niveau + rewarded ads
2. **Token cost** par upgrade à chaque tier (scaling steep à définir)
3. **Upgrade queue depth** : nombre d'items Shard-complets en attente, par tier
4. **Seuil de frustration** : définir explicitement quand la tension devient un mur

### Paramètre ajustable en live (au minimum un)
- Earn rate scaling selon la fréquence de session, **ou**
- Multiplicateur de coût Rare → Epic

## Scénarios à tester en session

### Scénario A — Session-scaled earn rate
Token earn augmente de **+0.5 par level completion au-delà de 3 niveaux/jour**, avec un plafond journalier à définir.
- Est-ce que ça résout la queue de l'Engaged sans sur-approvisionner le Casual ?

### Scénario B — Adoucir le saut Rare
Le coût en Tokens au tier Rare baisse de **25%**.
- Impact sur la queue depth et le temps pour atteindre Epic ?
- L'économie reste-t-elle tendue à Epic, ou la courbe est-elle aplatie ?

## Hypothèses à documenter
Le brief attend des chiffres inventés mais justifiés. Préparer :
- Ce qui a été supposé
- Ce dont on est le moins confiant
- Les vraies données qui permettraient de calibrer correctement

## Livrables attendus

- [ ] Simulateur Python (ou notebook) exécutable en live
- [ ] Paramètres ajustables clairement exposés
- [ ] Visualisation de la queue depth par profil et par tier dans le temps
- [ ] Définition explicite et codée du seuil tension → frustration
- [ ] Notes sur les hypothèses et les prompts utilisés
- [ ] Recommandation finale à formuler pour l'équipe design

## Structure suggérée du code

```
merge_rush_sim/
├── simulation.py       # moteur de simulation (earn, cost, queue)
├── scenarios.py        # Scénario A et B
├── config.py           # paramètres ajustables (earn rate, costs, caps)
├── visualize.py        # graphiques queue depth / time-to-Epic
└── main.py             # point d'entrée, CLI ou notebook
```
