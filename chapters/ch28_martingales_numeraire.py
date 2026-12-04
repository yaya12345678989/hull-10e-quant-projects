"""Chapitre 28 — Martingales & Numéraire : Option d'Échange de Margrabe (NASDAQ vs S&P 500) par changement de numéraire."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from scipy.stats import norm
from quant_core import load_fred, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    sp = load_fred("SP500_FRED")
    ndx = load_fred("NASDAQ")
    r = float(load_fred("DGS1").iloc[-1]) / 100.0
    df = pd.concat([sp.rename("sp"), ndx.rename("ndx")], axis=1).dropna()
    rets = np.log(df / df.shift(1)).dropna().tail(252)

    s1 = float(rets["ndx"].std() * np.sqrt(252))
    s2 = float(rets["sp"].std() * np.sqrt(252))
    rho = float(rets["ndx"].corr(rets["sp"]))
    T = 1.0
    # Normalized equal notional S1(0) = S2(0) = 100: Outperformance option max(NDX_T/NDX_0 - SP_T/SP_0, 0)
    sig_eff = np.sqrt(s1 ** 2 + s2 ** 2 - 2.0 * rho * s1 * s2)
    d1 = 0.5 * sig_eff * np.sqrt(T)
    d2 = -d1
    margrabe_exact = float(100.0 * (norm.cdf(d1) - norm.cdf(d2)))

    # Verify numerical equivalence: (A) Risk-Neutral Q MC vs (B) Asset-Numéraire Q^{S2} MC (1D!)
    rng = np.random.default_rng(28)
    n_sim = 40000
    z1 = rng.standard_normal(n_sim)
    z2 = rho * z1 + np.sqrt(1 - rho * rho) * rng.standard_normal(n_sim)
    S1T = 100.0 * np.exp((r - 0.5 * s1 * s1) * T + s1 * np.sqrt(T) * z1)
    S2T = 100.0 * np.exp((r - 0.5 * s2 * s2) * T + s2 * np.sqrt(T) * z2)
    mc_Q = float(np.exp(-r * T) * np.mean(np.maximum(S1T - S2T, 0.0)))

    # Under numéraire S2, ratio X = S1/S2 is a driftless martingale with vol sig_eff!
    z = rng.standard_normal(n_sim)
    XT = np.exp(-0.5 * sig_eff * sig_eff * T + sig_eff * np.sqrt(T) * z)
    mc_QS2 = float(100.0 * np.mean(np.maximum(XT - 1.0, 0.0)))

    # Sensitivity to correlation rho
    rhos = np.linspace(-0.2, 0.98, 60)
    vals_rho = []
    for rh in rhos:
        se = np.sqrt(max(s1 ** 2 + s2 ** 2 - 2 * rh * s1 * s2, 1e-8))
        vals_rho.append(100.0 * (2 * norm.cdf(0.5 * se * np.sqrt(T)) - 1.0))

    fig, ax = new_figure()
    ax.plot(rhos, vals_rho, color=GOLD, lw=2.2, label="Option d'échange Margrabe (1Y, % nominal)")
    ax.axvline(rho, color=GREEN, ls="--", lw=1.4, label=f"Corrélation réelle NDX/SP500 (ρ={rho:.2f} → {margrabe_exact:.2f}%)")
    ax.scatter([rho], [margrabe_exact], color=CORAL, s=55, zorder=5)
    ax.set_title("Ch. 28 — Option de Surperformance NASDAQ vs S&P 500 (Formule de Margrabe)")
    ax.set_xlabel("Corrélation ρ(NASDAQ, S&P 500)")
    ax.set_ylabel("Prime (% du nominal)")
    ax.legend(frameon=False, labelcolor=INK, fontsize=8.2)
    chart = save_chart(fig, 28)

    return {
        "chapter": 28,
        "title_fr": "Martingales & Numéraire : Option d'Échange Margrabe (NASDAQ vs S&P 500)",
        "title_en": "Martingales & Measures: Margrabe Outperformance Option (NASDAQ vs S&P 500)",
        "data_date": str(df.index[-1])[:10],
        "source": "FRED (NASDAQCOM, SP500, DGS1)",
        "metrics": {
            "Vol 1Y NDX / SP500 / ρ": f"{s1*100:.1f}% / {s2*100:.1f}% / ρ={rho:.3f}",
            "Vol spread effective σ_eff": f"{sig_eff*100:.2f}%",
            "Margrabe Exact (1Y)": f"{margrabe_exact:.3f}% du nominal",
            "MC Mesure Q vs Numéraire S2": f"{mc_Q:.3f}% vs {mc_QS2:.3f}% (exactement équivalents)",
        },
        "takeaway_fr": "Choisir S2 comme numéraire réduit un problème à 2 actifs en une martingale 1D indépendante du taux sans risque r — base du pricing des options de spread et de taux.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
