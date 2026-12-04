# Hull 10e — 37 Projets Quantitatifs & Salle des Marchés (Données Réelles)

Implémentation complète en **Python** des **37 chapitres** d'*Options, Futures et autres actifs dérivés* (John C. Hull, 10e édition), appliquée à des **données de marché réelles, datées et sourcées** (**FRED**, **U.S. Dept. of the Treasury**, **Open-Meteo Paris**).

> Auteur : **Yanis Kharbouch** — Ingénieur Finance Quantitative (ECE Paris) · ALM Treasury BNP Paribas · Concours QRT × ENS Top 1 %  
> Portfolio interactif : [yaya12345678989.github.io/yanis-kharbouch-portfolio](https://yaya12345678989.github.io/yanis-kharbouch-portfolio/)

---

## Architecture du dépôt

- `data/` — Données de marché réelles mises en cache (32 séries FRED 2020–déc. 2026, courbe US Treasury 1M–30Y au 03/12/2026, températures quotidiennes Paris 2021–2025).
- `scripts/fetch_real_data.py` — Pipeline de mise à jour des données réelles.
- `src/quant_core.py` — Moteur quantitatif partagé (bootstrap zéro-coupon, BSM & grecques, Black-76, CRR, SABR, solveur de volatilité implicite, thème graphique éditorial).
- `chapters/ch01_...py` → `chapters/ch37_...py` — **37 projets autonomes** (1 par chapitre du Hull), générant chacun un diagnostic chiffré et un graphique (`outputs/charts/ch01.png` → `ch37.png`).
- `run_all.py` — Exécute et vérifie les 37 chapitres d'un coup, et met à jour `RESULTS_SUMMARY.md` et `outputs/results.json`.

## Exécution

```bash
pip install -r requirements.txt
python3 run_all.py
```

Voir tous les résultats chiffrés et graphiques détaillés dans [`RESULTS_SUMMARY.md`](./RESULTS_SUMMARY.md).
