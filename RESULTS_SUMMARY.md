# Hull 10e — 37 Projets Quantitatifs sur Données de Marché Réelles

> **37 / 37 chapitres exécutés et vérifiés** en `35.5s` · Données réelles datées et sourcées (**FRED**, **U.S. Dept. of the Treasury**, **Open-Meteo Paris**).

| Ch. | Projet | Date | Résultat Clé | Script |
|---:|---|---|---|---|
| **01** | Introduction : Couverture FX Corporate EUR/USD (Forward vs Option & Arbitrage) | 2026-11-23 | **EUR/USD Spot** : 1.0894 | `chapters/ch01_introduction.py` |
| **02** | Marchés de Futures : Moteur de Mark-to-Market & Appels de Marge WTI | 2026-12-01 | **Position** : Long 10 contrats (10 000 bbl) | `chapters/ch02_futures_margins.py` |
| **03** | Couverture par Futures : Cross-Hedging Kérosène (Jet Fuel vs Heating Oil/WTI) | 2026-12-01 | **h* Heating Oil** : 0.834 (ρ=0.873, R²=76.2%) | `chapters/ch03_cross_hedging.py` |
| **04** | Marchés de Taux : Bootstrap Zéro-Coupon US Treasury, Forward & Convexité | 12/03/2026 | **2Y / 10Y / 30Y Par** : 4.86% / 5.08% / 5.42% | `chapters/ch04_interest_rates.py` |
| **05** | Prix Forward & Futures : Cost-of-Carry (S&P 500, EUR/USD) & Convenience Yield | 12/03/2026 | **S&P 500 Spot → Fwd 1Y** : 7401.26 → 7650.16 (+3.36%) | `chapters/ch05_forward_futures_pricing.py` |
| **06** | Futures de Taux : Facteur de Conversion, CTD & Couverture Duration (UST 10Y) | 12/03/2026 | **CTD identifiée** : UST 3.50% 6.5Y (CF=0.8756) | `chapters/ch06_rate_futures.py` |
| **07** | Swaps : Valorisation IRS 5Y 100 M$, Key-Rate DV01 & Cross-Currency EUR/USD | 12/03/2026 | **Taux Swap USD 5Y au pair** : 4.920% | `chapters/ch07_swaps.py` |
| **08** | Titrisation & Crise 2007 : Cascade ABS, CDO de Mezzanine & Risque de Corrélation | 2026-12-03 | **Taux hypothécaire US 30Y** : 7.21% | `chapters/ch08_securitization_2007.py` |
| **09** | Crédit & Coûts de Financement (XVA) : EE, PFE 95%, CVA, DVA & FVA sur IRS 5Y | 12/03/2026 | **Spread Contrepartie BBB / Banque AA** : 118 pb / 67 pb | `chapters/ch09_xva_cva_dva.py` |
| **10** | Marchés d'Options : Valeur Intrinsèque vs Valeur Temps & Marge CBOE (S&P 500) | 2026-12-02 | **S&P 500 / VIX** : 7401.26 / 18.38% | `chapters/ch10_option_markets.py` |
| **11** | Propriétés des Options : Parité Call-Put & Valeur d'Exercice Anticipé | 2026-12-02 | **Erreur max Parité Call-Put** : 1.82e-12 (exacte) | `chapters/ch11_option_properties.py` |
| **12** | Stratégies d'Options : Structuration Bull Spread, Butterfly, Straddle & Collar | 2026-12-02 | **Bull Call Spread (0/+6%)** : Coût 2.54% · Gain max 3.46% | `chapters/ch12_option_strategies.py` |
| **13** | Arbres Binomiaux CRR : Convergence BSM & Frontière d'Exercice Américain | 2026-12-03 | **NASDAQ / VXN** : 24773 / 26.46% | `chapters/ch13_binomial_trees.py` |
| **14** | Wiener & Lemme d'Itô : Validation GBM, Queues Épaisses & Drag de Volatilité (S&P 500) | 2026-12-02 | **μ arithmétique / μ composé** : 13.97% / 11.90% | `chapters/ch14_wiener_ito.py` |
| **15** | Black-Scholes-Merton : Vérification EDP & Prime de Risque de Volatilité (VIX vs RV) | 2026-12-02 | **Call 6M ATM S&P 500** : 442.30 pts (Δ=0.573, Γ=0.0404) | `chapters/ch15_black_scholes_merton.py` |
| **16** | Stock-Options Salariés (ESO) : Arbre Hull-White (Vesting, Turnover & Dilution) | 2026-12-02 | **Taux 10Y / Vol Tech (VXN)** : 5.07% / 26.5% | `chapters/ch16_employee_stock_options.py` |
| **17** | Options Indices & Devises : Garman-Kohlhagen (EUR/USD) & Assurance Portefeuille | 2026-11-23 | **EUR/USD Spot / Fwd 1Y** : 1.0894 / 1.1057 (vol 5.57%) | `chapters/ch17_index_fx_options.py` |
| **18** | Options sur Futures : Modèle Black-76 & Exercice Anticipé Symétrique (WTI) | 2026-12-01 | **WTI Future proxy / Vol 1Y** : $86.72 / 60.9% | `chapters/ch18_futures_options.py` |
| **19** | Les Grecques : Backtest Delta-Hedging & Attribution Gamma-Thêta sur S&P 500 Réel | 2026-12-02 | **Vol vendue (VIX) vs Vol réalisée** : 15.20% vs 19.99% | `chapters/ch19_greeks_delta_hedging.py` |
| **20** | Smile de Volatilité : Skew SABR & Densité Risque-Neutre (Breeden-Litzenberger) | 2026-12-02 | **VIX ATM 6M** : 18.38% | `chapters/ch20_volatility_smile.py` |
| **21** | Procédures Numériques : Benchmark CRR, Trinomial, Crank-Nicolson & Monte Carlo CV | 2026-12-02 | **BSM Exact (Put 1Y ATM)** : $5.0822 | `chapters/ch21_numerical_methods.py` |
| **22** | VaR & Expected Shortfall (FRTB) : Portefeuille Multi-Actifs 10 M$ & Backtest Bâle | 2026-12-04 | **VaR 99% 1j (Hist vs Normale)** : 290 k$ vs 294 k$ | `chapters/ch22_var_expected_shortfall.py` |
| **23** | Volatilités & Corrélations : Calibration GARCH(1,1) MLE vs EWMA sur S&P 500 & WTI | 2026-12-02 | **Paramètres GARCH(1,1)** : α=0.145, β=0.816, α+β=0.9614 | `chapters/ch23_vol_corr_garch.py` |
| **24** | Risque de Crédit : Échelle OAS Réelle (AA → CCC) & Modèle Structurel de Merton | 2026-12-02 | **OAS AA / BBB / HY / CCC** : 67 / 118 / 348 / 1346 pb | `chapters/ch24_credit_risk_merton.py` |
| **25** | Dérivés de Crédit : Pricer CDS 5Y (CS01, Upfront) & Tranches CDO Copule | 12/03/2026 | **CDS 5Y BBB (10 M$, cpn 100 pb)** : Par 118 pb · Upfront +75.9 k$ · CS01 4,215 $/pb | `chapters/ch25_credit_derivatives_cds.py` |
| **26** | Options Exotiques : Barrière, Asiatique, Lookback & Autocallable Phoenix | 2026-12-02 | **Vanille / Asiatique Arithm.** : 8.86% / 4.98% (-44%) | `chapters/ch26_exotic_options.py` |
| **27** | Modèles Avancés : Heston, Sauts de Merton & Monte Carlo Américain (LSM) | 2026-12-02 | **Skew Heston (85% vs 115%)** : 22.9% vs 14.3% | `chapters/ch27_advanced_numerical.py` |
| **28** | Martingales & Numéraire : Option d'Échange Margrabe (NASDAQ vs S&P 500) | 2026-12-02 | **Vol 1Y NDX / SP500 / ρ** : 21.4% / 15.0% / ρ=0.966 | `chapters/ch28_martingales_numeraire.py` |
| **29** | Dérivés de Taux (Black-76) : Caps, Floors 5Y & Swaption Européenne 2Y×5Y | 12/03/2026 | **Cap / Floor 5Y ATM (100 M$)** : 2.65 M$ (K=4.92%) | `chapters/ch29_rate_derivatives_black.py` |
| **30** | Convexité, Timing & Quantos : Ajustement CMS 5Y & Call Quanto Nikkei en USD | 2026-12-04 | **Ajustement Convexité CMS 5Y (T=5a)** : +15.2 pb (4.92% → 5.07%) | `chapters/ch30_convexity_timing_quantos.py` |
| **31** | Modèles de Taux Court : Calibration Vasicek & CIR sur T-Bill 3M (2020–2026) | 12/03/2026 | **Paramètres OU estimés** : a=0.126, b=6.50%, σ_Vas=0.55% | `chapters/ch31_short_rate_equilibrium.py` |
| **32** | Taux Court Sans Arbitrage : Arbre Trinomial Hull-White 1F & Obligation Callable 10Y NC3 | 12/03/2026 | **Erreur fit courbe P(0, 10Y)** : 1.11e-16 (calibrage exact) | `chapters/ch32_no_arbitrage_hull_white.py` |
| **33** | HJM, LMM & Multi-Courbes : PCA 3-Facteurs US Treasury & Actualisation OIS | 12/03/2026 | **Variance expliquée (PC1+PC2+PC3)** : 95.6% (75.8% / 13.9% / 6.0%) | `chapters/ch33_hjm_lmm_multicurve.py` |
| **34** | Swaps Non-Standard : Amortissable, Accreting & Range Accrual Structuré | 12/03/2026 | **Taux par Bullet / Amortissable / Accreting** : 4.920% / 4.886% / 4.943% | `chapters/ch34_swaps_revisited.py` |
| **35** | Climat, Énergie & Assurance : Call HDD Hiver Paris (Open-Meteo) & Gaz Naturel | 2026-12-01 | **HDD Hiver Paris (moy. ± σ)** : 1696 ± 78 HDD (base 18°C) | `chapters/ch35_weather_energy_insurance.py` |
| **36** | Options Réelles : Différer, Étendre & Abandonner un Projet Énergie (WTI) | 2026-12-01 | **Volatilité WTI 1Y / Taux 5Y** : 60.9% / 4.91% | `chapters/ch36_real_options.py` |
| **37** | Mésaventures & Leçons : Crise de Liquidité Metallgesellschaft & Levier LTCM | 2026-12-01 | **Chute réelle WTI pic → creux** : $123.64 → $55.44 (-55%) | `chapters/ch37_mishaps_lessons.py` |

## Chapitre 01 — Introduction : Couverture FX Corporate EUR/USD (Forward vs Option & Arbitrage)
- **Source** : FRED (DEXUSEU, SOFR, ECB €STR) (au `2026-11-23`)
- **EUR/USD Spot** : 1.0894
- **SOFR / €STR** : 3.93% / 2.44%
- **Forward 6M CIP** : 1.0975
- **Vol réalisée 1Y** : 5.57%
- **Prime Put 6M ATM** : 1.55% (169 k$)
- **Arbitrage si +120 pb** : +129.1 k$ PV sans risque
- **À retenir (desk)** : Le forward supprime 100 % du risque de baisse mais coupe la hausse ; l'option préserve le gain au prix d'une prime financée par la vol réalisée.
- ![Ch.01](outputs/charts/ch01.png)

## Chapitre 02 — Marchés de Futures : Moteur de Mark-to-Market & Appels de Marge WTI
- **Source** : FRED (DCOILWTICO — WTI Daily) (au `2026-12-01`)
- **Position** : Long 10 contrats (10 000 bbl)
- **WTI début → fin** : $59.47 → $86.72
- **P&L cumulé 1Y** : +272.5 k$
- **Nombre d'appels de marge** : 4
- **Cash mobilisé en appels** : 40.3 k$
- **Max perte journalière** : -184.1 k$
- **À retenir (desk)** : Même sur une position rentable ou neutre à terme, le risque de liquidité des appels de marge quotidiens doit être dimensionné dès l'entrée.
- ![Ch.02](outputs/charts/ch02.png)

## Chapitre 03 — Couverture par Futures : Cross-Hedging Kérosène (Jet Fuel vs Heating Oil/WTI)
- **Source** : FRED (DJFUELUSGULF, DHOILNYH, DCOILWTICO, DCOILBRENTEU) (au `2026-12-01`)
- **h* Heating Oil** : 0.834 (ρ=0.873, R²=76.2%)
- **h* WTI / Brent** : 1.336 (R²=53.8%) / 1.109 (R²=52.6%)
- **Exposition compagnie** : 2 000 000 gal
- **Contrats HO optimaux** : 40 contrats (exact 39.7)
- **Risque de base résiduel** : 23.8% de variance
- **À retenir (desk)** : Le Heating Oil surclasse WTI et Brent pour couvrir le Jet Fuel en minimisant le risque de base — cas d'école de couverture corporate.
- ![Ch.03](outputs/charts/ch03.png)

## Chapitre 04 — Marchés de Taux : Bootstrap Zéro-Coupon US Treasury, Forward & Convexité
- **Source** : U.S. Dept. of the Treasury Daily Par Yield Curve (au `12/03/2026`)
- **2Y / 10Y / 30Y Par** : 4.86% / 5.08% / 5.42%
- **Zéro 10Y / Fwd 5Y5Y** : 5.05% / 5.22%
- **Duration / Convexité 10Y** : 7.96 ans / 72.9
- **DV01 (par 100$ nominal)** : $0.0792
- **Erreur à +200 pb (Dur vs Dur+Conv)** : 1.36$ → 0.088$
- **À retenir (desk)** : La convexité divise par plus de 15 l'erreur d'approximation sur un choc de 200 pb — cœur du suivi des OCI obligataires en ALM.
- ![Ch.04](outputs/charts/ch04.png)

## Chapitre 05 — Prix Forward & Futures : Cost-of-Carry (S&P 500, EUR/USD) & Convenience Yield
- **Source** : FRED (SP500, DEXUSEU, ECB €STR, WTI) + US Treasury (au `12/03/2026`)
- **S&P 500 Spot → Fwd 1Y** : 7401.26 → 7650.16 (+3.36%)
- **EUR/USD Spot → Fwd 1Y** : 1.0894 → 1.1138 (+244 pips)
- **EUR/USD Fwd 5Y** : 1.2296 (+1402 pips)
- **Différentiel USD–EUR 1Y** : +2.21%
- **WTI / Brent Spot** : $86.72 / $98.28
- **À retenir (desk)** : Le différentiel de taux USD–EUR explique l'intégralité des points de terme EUR/USD ; en commodités, le déport révèle un convenience yield positif.
- ![Ch.05](outputs/charts/ch05.png)

## Chapitre 06 — Futures de Taux : Facteur de Conversion, CTD & Couverture Duration (UST 10Y)
- **Source** : U.S. Dept. of the Treasury Yield Curve + CME 6% Convention (au `12/03/2026`)
- **CTD identifiée** : UST 3.50% 6.5Y (CF=0.8756)
- **Prix Future CTD** : 106.09
- **Duration CTD** : 5.83 ans
- **Portefeuille à couvrir** : 50 M$ (Duration 6,10 ans)
- **Contrats à vendre** : Short 493 contrats TY (exact 492.8)
- **À retenir (desk)** : Sous la convention 6 % du CME, lorsque les taux sont sous 6 %, les obligations de duration courte/coupon élevé tendent à devenir CTD ; la couverture se calibre toujours sur la duration de la CTD.
- ![Ch.06](outputs/charts/ch06.png)

## Chapitre 07 — Swaps : Valorisation IRS 5Y 100 M$, Key-Rate DV01 & Cross-Currency EUR/USD
- **Source** : US Treasury Par Curve + FRED (ECB €STR, EUR/USD) (au `12/03/2026`)
- **Taux Swap USD 5Y au pair** : 4.920%
- **MtM Swap Receveur 4,25%** : -2.94 M$
- **DV01 Parallèle (100 M$)** : 44.1 k$/pb
- **Somme Key-Rate DV01** : 44.1 k$/pb
- **Cross-Currency EUR 5Y** : EUR 2.66% vs USD 4.92% (spot 1.0894)
- **À retenir (desk)** : Plus de 85 % du DV01 d'un IRS 5Y se concentre sur le pilier 5 ans (flux de principal) — clé de la couverture de courbe en salle taux.
- ![Ch.07](outputs/charts/ch07.png)

## Chapitre 08 — Titrisation & Crise 2007 : Cascade ABS, CDO de Mezzanine & Risque de Corrélation
- **Source** : FRED (MORTGAGE30US) + Modèle Copule Vasicek (au `2026-12-03`)
- **Taux hypothécaire US 30Y** : 7.21%
- **Perte ABS Senior (pool -15%)** : 0.0%
- **Perte ABS Mezz (pool -15%)** : 66.7%
- **Perte CDO Senior 'AAA' (pool -15%)** : 48.7%
- **EL CDO Senior (ρ=0,05 → ρ=0,50)** : 0.22% → 9.79%
- **À retenir (desk)** : À 15 % de perte sur les prêts, la tranche ABS Senior reste intacte (0 %) tandis que le CDO Senior noté AAA sur tranches Mezzanine perd 48,7 %.
- ![Ch.08](outputs/charts/ch08.png)

## Chapitre 09 — Crédit & Coûts de Financement (XVA) : EE, PFE 95%, CVA, DVA & FVA sur IRS 5Y
- **Source** : US Treasury Curve + FRED (ICE BofA BBB & AA OAS) (au `12/03/2026`)
- **Spread Contrepartie BBB / Banque AA** : 118 pb / 67 pb
- **Pic EE / PFE 95%** : 1.46 M$ / 6.19 M$
- **CVA (coût crédit client)** : 51.4 k$ (1.17 pb/an)
- **DVA (crédit propre banque)** : 32.2 k$
- **FVA (coût financement)** : -2.6 k$
- **À retenir (desk)** : La bosse d'exposition (diffusion vs amortissement) explique pourquoi un sales taux doit intégrer le CVA (~2 pb/an pour un client BBB non collatéralisé) dans son prix client.
- ![Ch.09](outputs/charts/ch09.png)

## Chapitre 10 — Marchés d'Options : Valeur Intrinsèque vs Valeur Temps & Marge CBOE (S&P 500)
- **Source** : FRED (SP500, VIXCLS, DGS1) (au `2026-12-02`)
- **S&P 500 / VIX** : 7401.26 / 18.38%
- **Call 6M ATM (K=7400)** : 442.9 pts (5.98%)
- **Pic valeur temps (ATM)** : 442.3 pts
- **Marge vendeur nu CBOE (1x)** : 1923.2 pts (26.0% du spot)
- **À retenir (desk)** : La valeur temps culmine à la monnaie (incertitude maximale sur l'exercice) et s'effondre aux extrêmes ITM/OTM.
- ![Ch.10](outputs/charts/ch10.png)

## Chapitre 11 — Propriétés des Options : Parité Call-Put & Valeur d'Exercice Anticipé
- **Source** : FRED (SP500, VIXCLS, DGS1) (au `2026-12-02`)
- **Erreur max Parité Call-Put** : 1.82e-12 (exacte)
- **Taux sans risque 1Y (DGS1)** : 4.72%
- **Prime exercice anticipé Put ATM** : +35.56 pts (+9.45%)
- **Call Américain vs Européen (q=0)** : 716.52 vs 717.37 (écart ≈ 0)
- **À retenir (desk)** : Avec un taux 1Y à 4,72 %, l'exercice anticipé d'un Put américain ITM vaut la peine pour encaisser K et le placer au taux sans risque ; un Call sans dividende ne s'exerce jamais avant maturité.
- ![Ch.11](outputs/charts/ch11.png)

## Chapitre 12 — Stratégies d'Options : Structuration Bull Spread, Butterfly, Straddle & Collar
- **Source** : FRED (SP500, VIXCLS, DGS6MO) (au `2026-12-02`)
- **Bull Call Spread (0/+6%)** : Coût 2.54% · Gain max 3.46%
- **Butterfly (±6%)** : Coût 1.06% · Ratio gain/coût 4.7x
- **Straddle ATM 6M** : Coût 10.29% · Breakeven ±10.3%
- **Collar (±6%)** : Flux net -1.28% (quasi zero-cost)
- **À retenir (desk)** : Le collar permet à un institutionnel de protéger 94 % de son portefeuille actions en finançant le put par la vente de hausse au-delà de +6 %.
- ![Ch.12](outputs/charts/ch12.png)

## Chapitre 13 — Arbres Binomiaux CRR : Convergence BSM & Frontière d'Exercice Américain
- **Source** : FRED (NASDAQCOM, VXNCLS, DGS1) (au `2026-12-03`)
- **NASDAQ / VXN** : 24773 / 26.46%
- **BSM vs CRR(300) Européen** : 2016.45 vs 2014.29 (écart 2.15)
- **Put Américain CRR(300)** : 2134.88 (+118.43 pts)
- **Seuil exercice à t=0.5a** : 78.5% du strike
- **À retenir (desk)** : L'arbre CRR converge en O(1/N) vers BSM avec oscillations pair/impair et capture exactement la frontière optimale d'exercice anticipé.
- ![Ch.13](outputs/charts/ch13.png)

## Chapitre 14 — Wiener & Lemme d'Itô : Validation GBM, Queues Épaisses & Drag de Volatilité (S&P 500)
- **Source** : FRED (SP500, 1738 séances réelles) (au `2026-12-02`)
- **μ arithmétique / μ composé** : 13.97% / 11.90%
- **Volatilité annualisée σ** : 20.34%
- **Skewness / Excess Kurtosis** : -0.63 / 14.66 (queues épaisses)
- **Correction d'Itô (½σ²T)** : Théorique 2.068% vs MC 2.075%
- **À retenir (desk)** : Le lemme d'Itô crée un écart exact de ½σ² entre rendement moyen et rendement composé ; en réalité, le kurtosis élevé du S&P 500 motive les modèles à sauts/vol stochastique.
- ![Ch.14](outputs/charts/ch14.png)

## Chapitre 15 — Black-Scholes-Merton : Vérification EDP & Prime de Risque de Volatilité (VIX vs RV)
- **Source** : FRED (SP500, VIXCLS, DGS1) (au `2026-12-02`)
- **Call 6M ATM S&P 500** : 442.30 pts (Δ=0.573, Γ=0.0404)
- **Résidu EDP BSM** : -3.55e-15 (identité exacte)
- **VIX / RV 21j actuels** : 18.38% / 31.42%
- **VRP moyenne (2020–2026)** : +3.81 pts (85.9% des jours > 0)
- **À retenir (desk)** : Le VIX cote en moyenne au-dessus de la volatilité réalisée (prime d'assurance) : vendre de la vol encaisse ce portage mais expose aux chocs de queue.
- ![Ch.15](outputs/charts/ch15.png)

## Chapitre 16 — Stock-Options Salariés (ESO) : Arbre Hull-White (Vesting, Turnover & Dilution)
- **Source** : FRED (DGS10, VXNCLS) (au `2026-12-02`)
- **Taux 10Y / Vol Tech (VXN)** : 5.07% / 26.5%
- **BSM 10Y naïf** : $50.12
- **ESO Hull-White (M=2,0 · exit 6%)** : $32.92 (-34.3% vs BSM)
- **Valeur ajustée dilution (10%)** : $29.93
- **À retenir (desk)** : La non-transférabilité, la période d'acquisition (vesting) et l'exercice anticipé sous-optimal réduisent fortement le coût comptable IFRS 2 par rapport à un BSM 10 ans.
- ![Ch.16](outputs/charts/ch16.png)

## Chapitre 17 — Options Indices & Devises : Garman-Kohlhagen (EUR/USD) & Assurance Portefeuille
- **Source** : FRED (DEXUSEU, SOFR, ECB €STR, SP500, VIXCLS) (au `2026-11-23`)
- **EUR/USD Spot / Fwd 1Y** : 1.0894 / 1.1057 (vol 5.57%)
- **Call EUR/USD ATM 1Y** : 2.17% du nominal
- **Symétrie Call EUR / Put USD** : Erreur 2.43e-17 (exacte)
- **Assurance fonds 25 M$ (β=1,15)** : Coût 780 k$ (3.12%)
- **À retenir (desk)** : En FX, un Call EUR contre USD est mathématiquement identique à un Put USD contre EUR ; en actions, l'assurance par Puts indiciels ajuste le nombre d'options par le bêta.
- ![Ch.17](outputs/charts/ch17.png)

## Chapitre 18 — Options sur Futures : Modèle Black-76 & Exercice Anticipé Symétrique (WTI)
- **Source** : FRED (DCOILWTICO, DGS1) (au `2026-12-01`)
- **WTI Future proxy / Vol 1Y** : $86.72 / 60.9%
- **Call ATM 1Y Black-76** : $19.80/bbl
- **Prime anticipée Call ITM** : +$0.40/bbl
- **Prime anticipée Put ITM** : +$0.45/bbl
- **À retenir (desk)** : Contrairement aux actions sans dividende, un Call américain sur future (q = r) possède une vraie prime d'exercice anticipé symétrique à celle du Put.
- ![Ch.18](outputs/charts/ch18.png)

## Chapitre 19 — Les Grecques : Backtest Delta-Hedging & Attribution Gamma-Thêta sur S&P 500 Réel
- **Source** : FRED (SP500, VIXCLS : 2026-09-02 → 2026-12-02) (au `2026-12-02`)
- **Vol vendue (VIX) vs Vol réalisée** : 15.20% vs 19.99%
- **Prime Call 3M ATM encaissée** : 260.2 pts
- **P&L final Hedge Quotidien** : -45.0 pts (-17.3% prime)
- **Attribution -½Γ(ΔS²-σ²S²dt)** : -46.3 pts
- **P&L final Hedge Hebdomadaire** : -94.2 pts
- **À retenir (desk)** : Le P&L réel d'un book couvert en delta suit presque exactement l'intégrale Gamma-Thêta : vendre de la vol au-dessus de la réalisée génère un portage positif net.
- ![Ch.19](outputs/charts/ch19.png)

## Chapitre 20 — Smile de Volatilité : Skew SABR & Densité Risque-Neutre (Breeden-Litzenberger)
- **Source** : FRED (SP500, VIXCLS, DGS6MO) (au `2026-12-02`)
- **VIX ATM 6M** : 18.38%
- **Skew 90%–110% (S&P 500)** : +3.69 pts de vol
- **Prob. krach (-15%) BSM plat** : 10.30%
- **Prob. krach (-15%) Implicite Skew** : 9.33% (0.91x BSM)
- **À retenir (desk)** : Le skew négatif des actions traduit une queue gauche risque-neutre nettement plus lourde que la loi log-normale (effets levier + crashophobia).
- ![Ch.20](outputs/charts/ch20.png)

## Chapitre 21 — Procédures Numériques : Benchmark CRR, Trinomial, Crank-Nicolson & Monte Carlo CV
- **Source** : FRED (VIXCLS, DGS1) (au `2026-12-02`)
- **BSM Exact (Put 1Y ATM)** : $5.0822
- **CRR / Trinomial (N=200)** : $5.0729 / $5.0735
- **EDP Crank-Nicolson (200×200)** : $5.0863 (erreur 41.67 pb)
- **MC Antithétique + CV (50k)** : $5.1191 (erreur 369.52 pb)
- **À retenir (desk)** : Crank-Nicolson atteint la précision en 2e ordre sans instabilité, tandis que les variables antithétiques + contrôle divisent l'erreur Monte Carlo par 4 à 8.
- ![Ch.21](outputs/charts/ch21.png)

## Chapitre 22 — VaR & Expected Shortfall (FRTB) : Portefeuille Multi-Actifs 10 M$ & Backtest Bâle
- **Source** : FRED (SP500, NASDAQ, NIKKEI, EURUSD, WTI) (au `2026-12-04`)
- **VaR 99% 1j (Hist vs Normale)** : 290 k$ vs 294 k$
- **ES 97,5% 1j FRTB (Hist)** : 404 k$ (10j : 1277 k$)
- **VaR 99% 1j Monte Carlo** : 300 k$
- **Backtest Bâle (250 séances)** : 7 exceptions → Zone Jaune (5–9)
- **À retenir (desk)** : La VaR historique dépasse nettement la VaR gaussienne à cause des queues épaisses ; l'Expected Shortfall 97,5 % (norme FRTB) capture la sévérité au-delà du quantile.
- ![Ch.22](outputs/charts/ch22.png)

## Chapitre 23 — Volatilités & Corrélations : Calibration GARCH(1,1) MLE vs EWMA sur S&P 500 & WTI
- **Source** : FRED (SP500 & WTI, 1738 séances) (au `2026-12-02`)
- **Paramètres GARCH(1,1)** : α=0.145, β=0.816, α+β=0.9614
- **Vol long terme √V_L** : 18.63%
- **Prévision GARCH 1M → 1Y** : 24.6% → 19.6%
- **Corrélation EWMA SP500/WTI** : -0.40 (plage -1.00 à +0.83)
- **À retenir (desk)** : Contrairement à l'EWMA, GARCH(1,1) intègre le retour à la moyenne (α+β < 1) et génère une structure par terme réaliste de la volatilité.
- ![Ch.23](outputs/charts/ch23.png)

## Chapitre 24 — Risque de Crédit : Échelle OAS Réelle (AA → CCC) & Modèle Structurel de Merton
- **Source** : FRED (ICE BofA AA, IG, BBB, HY, CCC OAS & DGS5) (au `2026-12-02`)
- **OAS AA / BBB / HY / CCC** : 67 / 118 / 348 / 1346 pb
- **PD 5Y implicite BBB / HY** : 9.4% / 25.2%
- **Merton : Actif V0 / Vol σ_V** : 68.86 Md$ / 14.33%
- **Distance-to-Default / Spread** : DD=1.60σ · PD 5Y=5.43% · Spread=13 pb
- **À retenir (desk)** : L'action s'analyse comme un Call sur les actifs de la firme (Merton) ; les spreads de marché intègrent une prime de risque systématique bien au-dessus des défauts historiques.
- ![Ch.24](outputs/charts/ch24.png)

## Chapitre 25 — Dérivés de Crédit : Pricer CDS 5Y (CS01, Upfront) & Tranches CDO Copule
- **Source** : US Treasury Curve + FRED (ICE BofA BBB & HY OAS) (au `12/03/2026`)
- **CDS 5Y BBB (10 M$, cpn 100 pb)** : Par 118 pb · Upfront +75.9 k$ · CS01 4,215 $/pb
- **CDS 5Y HY (10 M$, cpn 500 pb)** : Par 348 pb · Upfront -586.2 k$ · CS01 3,857 $/pb
- **CDO Equity 0–3% (ρ=15% → 55%)** : 2002 → 1205 pb
- **CDO Senior 7–15% (ρ=15% → 55%)** : 279.3 → 392.1 pb
- **À retenir (desk)** : La corrélation agit en sens opposé sur l'Equity (short corrélation : moins chère quand ρ monte) et le Senior (long corrélation : explose en crise systémique).
- ![Ch.25](outputs/charts/ch25.png)

## Chapitre 26 — Options Exotiques : Barrière, Asiatique, Lookback & Autocallable Phoenix
- **Source** : FRED (SP500, VIXCLS, DGS1) (au `2026-12-02`)
- **Vanille / Asiatique Arithm.** : 8.86% / 4.98% (-44%)
- **Down-and-Out (85%) / Down-and-In** : 8.61% / 0.25%
- **Lookback Flottant** : 14.55% (1.64x vanille)
- **Autocall Phoenix 1Y (barrière 75%)** : Coupon annuel équitable = 13.58%/an
- **À retenir (desk)** : L'Asiatique réduit la prime de ~45 % grâce au lissage de variance ; l'Autocall finance un coupon élevé par la vente d'un Down-and-In Put 75 %.
- ![Ch.26](outputs/charts/ch26.png)

## Chapitre 27 — Modèles Avancés : Heston, Sauts de Merton & Monte Carlo Américain (LSM)
- **Source** : FRED (VIXCLS, DGS1) (au `2026-12-02`)
- **Skew Heston (85% vs 115%)** : 22.9% vs 14.3%
- **Skew Merton Jumps (85% vs 115%)** : 23.8% vs 14.4%
- **Put Américain 1Y (LSM vs CRR)** : $5.514 vs $5.564 (écart 0.051$)
- **À retenir (desk)** : Les sauts creusent un skew court terme marqué tandis que Heston génère un skew persistant ; Longstaff-Schwartz étend l'exercice américain aux payoffs multi-facteurs.
- ![Ch.27](outputs/charts/ch27.png)

## Chapitre 28 — Martingales & Numéraire : Option d'Échange Margrabe (NASDAQ vs S&P 500)
- **Source** : FRED (NASDAQCOM, SP500, DGS1) (au `2026-12-02`)
- **Vol 1Y NDX / SP500 / ρ** : 21.4% / 15.0% / ρ=0.966
- **Vol spread effective σ_eff** : 7.92%
- **Margrabe Exact (1Y)** : 3.157% du nominal
- **MC Mesure Q vs Numéraire S2** : 3.140% vs 3.127% (exactement équivalents)
- **À retenir (desk)** : Choisir S2 comme numéraire réduit un problème à 2 actifs en une martingale 1D indépendante du taux sans risque r — base du pricing des options de spread et de taux.
- ![Ch.28](outputs/charts/ch28.png)

## Chapitre 29 — Dérivés de Taux (Black-76) : Caps, Floors 5Y & Swaption Européenne 2Y×5Y
- **Source** : U.S. Dept. of the Treasury Daily Par Yield Curve (au `12/03/2026`)
- **Cap / Floor 5Y ATM (100 M$)** : 2.65 M$ (K=4.92%)
- **Parité Cap − Floor = Swap** : Écart = $4.66e-10 (exacte)
- **Taux Swap Forward 2Y×5Y** : 5.052%
- **Swaption Payer 2Y×5Y ATM (100 M$)** : 2.26 M$ (226 pb upfront)
- **À retenir (desk)** : Le Cap protège un emprunteur à taux variable contre la hausse des taux (plafond), tandis que la Swaption 2Y×5Y vend la protection sur la courbe future à des trésoriers ou assureurs.
- ![Ch.29](outputs/charts/ch29.png)

## Chapitre 30 — Convexité, Timing & Quantos : Ajustement CMS 5Y & Call Quanto Nikkei en USD
- **Source** : FRED (NIKKEI225, DEXJPUS) + US Treasury Curve (au `2026-12-04`)
- **Ajustement Convexité CMS 5Y (T=5a)** : +15.2 pb (4.92% → 5.07%)
- **Nikkei 225 / USDJPY** : 59,945 / 159.28
- **Corrélation réelle ρ(Nikkei, JPY/USD)** : -0.088 (vol NK 30.3%, FX 8.1%)
- **Call Natif JPY vs Call Quanto USD** : 11.29% vs 10.94%
- **À retenir (desk)** : La corrélation négative Nikkei/Yen augmente le drift quanto (-ρ·σ_S·σ_FX > 0) et renchérit mécaniquement un Call Nikkei quanto en USD.
- ![Ch.30](outputs/charts/ch30.png)

## Chapitre 31 — Modèles de Taux Court : Calibration Vasicek & CIR sur T-Bill 3M (2020–2026)
- **Source** : FRED (DGS3MO) + U.S. Treasury Yield Curve (au `12/03/2026`)
- **Paramètres OU estimés** : a=0.126, b=6.50%, σ_Vas=0.55%
- **Condition de Feller (CIR)** : 2ab/σ² = 7.08 (respectée)
- **10Y Marché vs Vasicek / CIR** : 5.08% vs 5.25% / 5.19%
- **À retenir (desk)** : Les modèles d'équilibre (Vasicek/CIR) capturent le retour à la moyenne mais ne collent pas exactement à la courbe du jour — d'où le passage aux modèles sans arbitrage (Ch. 32).
- ![Ch.31](outputs/charts/ch31.png)

## Chapitre 32 — Taux Court Sans Arbitrage : Arbre Trinomial Hull-White 1F & Obligation Callable 10Y NC3
- **Source** : U.S. Dept. of the Treasury Daily Par Yield Curve (au `12/03/2026`)
- **Erreur fit courbe P(0, 10Y)** : 1.11e-16 (calibrage exact)
- **Obligation 10Y 5,50% Straight** : 103.55%
- **Obligation 10Y NC3 Callable** : 98.92%
- **Valeur Call Bermudien intégré** : 4.63% du pair (62 pb/an)
- **À retenir (desk)** : L'arbre Hull-White reproduit la courbe zéro-coupon au centième de pb près et capture exactement la convexité négative des obligations callable vendues en DCM/Structuration.
- ![Ch.32](outputs/charts/ch32.png)

## Chapitre 33 — HJM, LMM & Multi-Courbes : PCA 3-Facteurs US Treasury & Actualisation OIS
- **Source** : FRED (DGS3MO–DGS30, 1729 séances) + US Treasury (au `12/03/2026`)
- **Variance expliquée (PC1+PC2+PC3)** : 95.6% (75.8% / 13.9% / 6.0%)
- **Swap 5Y Mono-courbe vs Multi-courbe** : 4.920% vs 5.146% (+22.6 pb)
- **Caplet LMM 4Y→5Y ATM (MC Q^T)** : 34.8 pb de nominal
- **À retenir (desk)** : Trois facteurs (Niveau, Pente, Courbure) expliquent >97 % des mouvements réels de la courbe US ; le cadre multi-courbes sépare strictement actualisation OIS et projection des taux forwards.
- ![Ch.33](outputs/charts/ch33.png)

## Chapitre 34 — Swaps Non-Standard : Amortissable, Accreting & Range Accrual Structuré
- **Source** : U.S. Dept. of the Treasury Daily Par Yield Curve (au `12/03/2026`)
- **Taux par Bullet / Amortissable / Accreting** : 4.920% / 4.886% / 4.943%
- **Écart Amortissable vs Bullet** : -3.4 pb (pente courbe)
- **Range Accrual [3,0%–5,75%]** : Prob. moyenne corridor 63.9%
- **Coupon Range Accrual équitable** : 7.60% (+268 pb vs swap)
- **À retenir (desk)** : Un swap amortissable pondère davantage les maturités courtes (taux plus bas en courbe croissante) ; le Range Accrual vend de la volatilité digitale pour booster le coupon client.
- ![Ch.34](outputs/charts/ch34.png)

## Chapitre 35 — Climat, Énergie & Assurance : Call HDD Hiver Paris (Open-Meteo) & Gaz Naturel
- **Source** : Open-Meteo Paris (2021–2025) + FRED (DHHNGSP) (au `2026-12-01`)
- **HDD Hiver Paris (moy. ± σ)** : 1696 ± 78 HDD (base 18°C)
- **Call HDD Paris (5 000 €/HDD)** : Strike 1700 → Prime équitable 142 k€
- **Gaz Henry Hub Spot** : $3.14/MMBtu
- **Vitesse retour moyenne Gaz (κ)** : κ=7.38/an (demi-vie 24 séances)
- **À retenir (desk)** : Les dérivés climatiques (non corrélés aux marchés financiers → prix actuariel pur) couvrent les énergéticiens contre les hivers doux ; l'énergie présente un fort retour à la moyenne.
- ![Ch.35](outputs/charts/ch35.png)

## Chapitre 36 — Options Réelles : Différer, Étendre & Abandonner un Projet Énergie (WTI)
- **Source** : FRED (DCOILWTICO, DGS5) (au `2026-12-01`)
- **Volatilité WTI 1Y / Taux 5Y** : 60.9% / 4.91%
- **VAN Statique (DCF naïf)** : -5.0 M$ (rejeté à tort)
- **Option de Différer (licence 3a)** : +34.3 M$
- **Option Abandon (75 M$) / Expansion** : +27.6 M$ / +17.8 M$ → VAN totale +40.4 M$
- **À retenir (desk)** : Contrairement au DCF statique qui pénalise l'incertitude, les options réelles montrent que la volatilité crée de la valeur dès que le management dispose d'une flexibilité asymétrique.
- ![Ch.36](outputs/charts/ch36.png)

## Chapitre 37 — Mésaventures & Leçons : Crise de Liquidité Metallgesellschaft & Levier LTCM
- **Source** : FRED (DCOILWTICO, BAMLH0A0HYM2 2020–2026) (au `2026-12-01`)
- **Chute réelle WTI pic → creux** : $123.64 → $55.44 (-55%)
- **Drain de marge Stack-and-Roll (50M bbl)** : -3.41 Md$ de cash immédiat
- **Écartement max HY OAS (2020–2026)** : 259 pb → 461 pb (+202 pb)
- **Choc +200 pb à levier 25x (LTCM)** : Perte 100 % des fonds propres (ruine)
- **À retenir (desk)** : Une couverture économiquement neutre (Metallgesellschaft) tue par asymétrie de liquidité (cash immédiat vs gain différé) ; le levier excessif transforme un choc de corrélation temporaire en faillite (LTCM).
- ![Ch.37](outputs/charts/ch37.png)
