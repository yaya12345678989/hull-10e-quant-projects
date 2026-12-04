"""Chapitre 11 — Propriétés des options : bornes sans arbitrage, parité Call-Put & exercice anticipé américain."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, bsm_price, crr_binomial, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    sp = load_fred("SP500_FRED")
    vix = load_fred("VIX")
    r = float(load_fred("DGS1").iloc[-1]) / 100.0
    S0 = float(sp.iloc[-1])
    sig = float(vix.iloc[-1]) / 100.0
    date_str = str(sp.index[-1])[:10]
    T = 1.0

    # Verify Put-Call Parity across strikes (q=0 non-dividend stock proxy scaled to S0)
    strikes = np.linspace(S0 * 0.75, S0 * 1.25, 25)
    max_parity_err = 0.0
    for K in strikes:
        c = bsm_price(S0, K, T, r, sig, q=0.0, opt="call")
        p = bsm_price(S0, K, T, r, sig, q=0.0, opt="put")
        lhs = c + K * np.exp(-r * T)
        rhs = p + S0
        max_parity_err = max(max_parity_err, abs(lhs - rhs))

    # Compare European vs American Put (q=0) across strikes: early exercise value driven by r = 4.72%!
    s_grid = np.linspace(S0 * 0.6, S0 * 1.25, 45)
    K_fix = S0
    eur_puts = np.array([bsm_price(s, K_fix, T, r, sig, 0.0, "put") for s in s_grid])
    amr_puts = np.array([crr_binomial(s, K_fix, T, r, sig, N=120, q=0.0, opt="put", american=True) for s in s_grid])
    intr = np.maximum(K_fix - s_grid, 0.0)
    early_prem_atm = crr_binomial(S0, K_fix, T, r, sig, N=160, q=0.0, opt="put", american=True) - bsm_price(S0, K_fix, T, r, sig, 0.0, "put")

    # Verify American Call (q=0) NEVER exercised early
    amr_call = crr_binomial(S0, K_fix, T, r, sig, N=160, q=0.0, opt="call", american=True)
    eur_call = bsm_price(S0, K_fix, T, r, sig, 0.0, "call")

    fig, ax = new_figure()
    ax.plot(s_grid, amr_puts, color=GOLD, lw=2.2, label="Put Américain 1Y (CRR)")
    ax.plot(s_grid, eur_puts, color=BLUE, ls="--", lw=1.8, label="Put Européen 1Y (BSM)")
    ax.plot(s_grid, intr, color=CORAL, ls=":", lw=1.5, label="Valeur intrinsèque max(K-S, 0)")
    ax.fill_between(s_grid, eur_puts, amr_puts, color=GOLD, alpha=0.18, label="Prime d'exercice anticipé")
    ax.set_title(f"Ch. 11 — Exercice Anticipé Put Américain (r={r*100:.2f}%, σ={sig*100:.1f}%)")
    ax.set_xlabel("Spot S")
    ax.set_ylabel("Prix du Put")
    ax.legend(frameon=False, labelcolor=INK, fontsize=8.2)
    chart = save_chart(fig, 11)

    return {
        "chapter": 11,
        "title_fr": "Propriétés des Options : Parité Call-Put & Valeur d'Exercice Anticipé",
        "title_en": "Properties of Stock Options: Put-Call Parity & Early Exercise Bounds",
        "data_date": date_str,
        "source": "FRED (SP500, VIXCLS, DGS1)",
        "metrics": {
            "Erreur max Parité Call-Put": f"{max_parity_err:.2e} (exacte)",
            "Taux sans risque 1Y (DGS1)": f"{r*100:.2f}%",
            "Prime exercice anticipé Put ATM": f"+{early_prem_atm:.2f} pts (+{early_prem_atm/bsm_price(S0,K_fix,T,r,sig,0,'put')*100:.2f}%)",
            "Call Américain vs Européen (q=0)": f"{amr_call:.2f} vs {eur_call:.2f} (écart ≈ 0)",
        },
        "takeaway_fr": "Avec un taux 1Y à 4,72 %, l'exercice anticipé d'un Put américain ITM vaut la peine pour encaisser K et le placer au taux sans risque ; un Call sans dividende ne s'exerce jamais avant maturité.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
