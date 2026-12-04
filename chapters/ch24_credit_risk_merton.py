"""Chapitre 24 — Risque de crédit : Taux de hasard implicites (ICE BofA OAS réels) & Modèle Structurel de Merton."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from scipy.optimize import root
from scipy.stats import norm
from quant_core import load_fred, bsm_price, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, PURPLE, INK


def run():
    r5 = float(load_fred("DGS5").iloc[-1]) / 100.0
    oas_map = {
        "AA": float(load_fred("AA_OAS").iloc[-1]) / 100.0,
        "IG Total": float(load_fred("IG_OAS").iloc[-1]) / 100.0,
        "BBB": float(load_fred("BBB_OAS").iloc[-1]) / 100.0,
        "HY Total": float(load_fred("HY_OAS").iloc[-1]) / 100.0,
        "CCC": float(load_fred("CCC_OAS").iloc[-1]) / 100.0,
    }
    date_str = str(load_fred("HY_OAS").index[-1])[:10]

    # 1. Implied hazard rates & 5Y risk-neutral cumulative default probabilities (Recovery R = 40%)
    R = 0.40
    hazards = {k: s / (1.0 - R) for k, s in oas_map.items()}
    pd_5y = {k: (1.0 - np.exp(-lam * 5.0)) * 100.0 for k, lam in hazards.items()}

    # 2. Merton structural model: solve (V0, sigma_V) from Equity E0=30B, sigma_E=32%, Debt D=50B, T=5Y
    E0, sig_E, D, T = 30.0, 0.32, 50.0, 5.0

    def merton_eqs(x):
        V, sV = x
        if V <= 1.0 or sV <= 1e-4:
            return [1e6, 1e6]
        d1 = (np.log(V / D) + (r5 + 0.5 * sV * sV) * T) / (sV * np.sqrt(T))
        d2 = d1 - sV * np.sqrt(T)
        E_mod = V * norm.cdf(d1) - D * np.exp(-r5 * T) * norm.cdf(d2)
        sE_mod = (V / E_mod) * norm.cdf(d1) * sV
        return [E_mod - E0, sE_mod - sig_E]

    sol = root(merton_eqs, [E0 + D * np.exp(-r5 * T), 0.16])
    V0, sig_V = float(sol.x[0]), float(sol.x[1])
    d2_rn = (np.log(V0 / D) + (r5 - 0.5 * sig_V * sig_V) * T) / (sig_V * np.sqrt(T))
    merton_pd_5y = float(norm.cdf(-d2_rn) * 100.0)
    debt_val = V0 - E0
    merton_spread_bps = (-np.log(debt_val / D) / T - r5) * 1e4

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ratings = list(oas_map.keys())
    spreads_bps = [oas_map[k] * 1e4 for k in ratings]
    ax1.bar(ratings, spreads_bps, color=[GREEN, BLUE, GOLD, CORAL, PURPLE], width=0.55)
    for i, v in enumerate(spreads_bps):
        ax1.text(i, v + 25, f"{v:.0f} pb", ha="center", color=INK, fontsize=8.5)
    ax1.set_title(f"Spreads Crédit Réels ICE BofA OAS ({date_str})")
    ax1.set_ylabel("Spread OAS (pb)")

    ax2.bar(ratings, [pd_5y[k] for k in ratings], color=[GREEN, BLUE, GOLD, CORAL, PURPLE], width=0.55)
    for i, k in enumerate(ratings):
        ax2.text(i, pd_5y[k] + 1.5, f"{pd_5y[k]:.1f}%", ha="center", color=INK, fontsize=8.5)
    ax2.set_title("Probabilité de Défaut Cumulée 5Y Risque-Neutre (R=40%)")
    ax2.set_ylabel("PD 5Y implicite (%)")
    chart = save_chart(fig, 24)

    return {
        "chapter": 24,
        "title_fr": "Risque de Crédit : Échelle OAS Réelle (AA → CCC) & Modèle Structurel de Merton",
        "title_en": "Credit Risk: Real ICE BofA OAS Hazard Ladder & Merton Structural Model",
        "data_date": date_str,
        "source": "FRED (ICE BofA AA, IG, BBB, HY, CCC OAS & DGS5)",
        "metrics": {
            "OAS AA / BBB / HY / CCC": f"{oas_map['AA']*1e4:.0f} / {oas_map['BBB']*1e4:.0f} / {oas_map['HY Total']*1e4:.0f} / {oas_map['CCC']*1e4:.0f} pb",
            "PD 5Y implicite BBB / HY": f"{pd_5y['BBB']:.1f}% / {pd_5y['HY Total']:.1f}%",
            "Merton : Actif V0 / Vol σ_V": f"{V0:.2f} Md$ / {sig_V*100:.2f}%",
            "Distance-to-Default / Spread": f"DD={d2_rn:.2f}σ · PD 5Y={merton_pd_5y:.2f}% · Spread={merton_spread_bps:.0f} pb",
        },
        "takeaway_fr": "L'action s'analyse comme un Call sur les actifs de la firme (Merton) ; les spreads de marché intègrent une prime de risque systématique bien au-dessus des défauts historiques.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
