"""Chapitre 10 — Marchés d'options : valeur intrinsèque vs valeur temps & appel de marge CBOE sur S&P 500."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, bsm_price, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    sp = load_fred("SP500_FRED")
    vix = load_fred("VIX")
    r = float(load_fred("DGS1").iloc[-1]) / 100.0
    S0 = float(sp.iloc[-1])
    sig = float(vix.iloc[-1]) / 100.0
    q = 0.0135
    date_str = str(sp.index[-1])[:10]

    strikes = np.linspace(S0 * 0.85, S0 * 1.15, 61)
    T = 0.5
    calls = np.array([bsm_price(S0, K, T, r, sig, q, "call") for K in strikes])
    intrinsic = np.maximum(S0 - strikes, 0.0)
    time_val = calls - intrinsic

    # CBOE uncovered call margin rule: max(20% S0 - OTM, 10% S0) + premium
    K_atm = round(S0 / 50) * 50
    prem_atm = bsm_price(S0, K_atm, T, r, sig, q, "call")
    otm = max(K_atm - S0, 0.0)
    cboe_margin = prem_atm + max(0.20 * S0 - otm, 0.10 * S0)

    fig, ax = new_figure()
    ax.plot(strikes, calls, color=GOLD, lw=2.2, label=f"Prime Call 6M (VIX={sig*100:.2f}%)")
    ax.plot(strikes, intrinsic, color=BLUE, ls="--", lw=1.5, label="Valeur intrinsèque max(S0-K, 0)")
    ax.fill_between(strikes, intrinsic, calls, color=GOLD, alpha=0.16, label="Valeur temps (pic à la monnaie)")
    ax.axvline(S0, color=GREEN, ls=":", lw=1.2, label=f"Spot S&P 500 = {S0:.0f}")
    ax.set_title(f"Ch. 10 — Décomposition Prime Option S&P 500 ({date_str})")
    ax.set_xlabel("Strike K")
    ax.set_ylabel("Prime (points d'indice)")
    ax.legend(frameon=False, labelcolor=INK, fontsize=8.2)
    chart = save_chart(fig, 10)

    return {
        "chapter": 10,
        "title_fr": "Marchés d'Options : Valeur Intrinsèque vs Valeur Temps & Marge CBOE (S&P 500)",
        "title_en": "Mechanics of Options Markets: Intrinsic vs Time Value & CBOE Margin (S&P 500)",
        "data_date": date_str,
        "source": "FRED (SP500, VIXCLS, DGS1)",
        "metrics": {
            "S&P 500 / VIX": f"{S0:.2f} / {sig*100:.2f}%",
            "Call 6M ATM (K={:.0f})".format(K_atm): f"{prem_atm:.1f} pts ({prem_atm/S0*100:.2f}%)",
            "Pic valeur temps (ATM)": f"{time_val.max():.1f} pts",
            "Marge vendeur nu CBOE (1x)": f"{cboe_margin:.1f} pts ({cboe_margin/S0*100:.1f}% du spot)",
        },
        "takeaway_fr": "La valeur temps culmine à la monnaie (incertitude maximale sur l'exercice) et s'effondre aux extrêmes ITM/OTM.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
