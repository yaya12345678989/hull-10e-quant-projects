"""Chapitre 15 — Black-Scholes-Merton : vérification EDP exacte & Prime de Risque de Volatilité (VIX vs RV 21j)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from quant_core import load_fred, bsm_price, bsm_greeks, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    sp = load_fred("SP500_FRED")
    vix = load_fred("VIX")
    r = float(load_fred("DGS1").iloc[-1]) / 100.0
    S0 = float(sp.iloc[-1])
    sig = float(vix.iloc[-1]) / 100.0
    q = 0.0135
    K, T = S0, 0.5

    # Exact verification of BSM PDE: Theta + (r-q)*S*Delta + 0.5*sigma^2*S^2*Gamma - r*V = 0
    V = bsm_price(S0, K, T, r, sig, q, "call")
    g = bsm_greeks(S0, K, T, r, sig, q, "call")
    pde_residual = g["theta"] + (r - q) * S0 * g["delta"] + 0.5 * (sig ** 2) * (S0 ** 2) * g["gamma"] - r * V

    # Empirical Volatility Risk Premium (VRP) = VIX - 21-day Realized Vol (2020-2026)
    rets = np.log(sp / sp.shift(1)).dropna()
    rv21 = rets.rolling(21).std() * np.sqrt(252) * 100.0
    df = pd.concat([vix.rename("VIX"), rv21.rename("RV21")], axis=1).dropna()
    df["VRP"] = df["VIX"] - df["RV21"]
    avg_vrp = float(df["VRP"].mean())
    pct_pos = float((df["VRP"] > 0).mean() * 100.0)

    fig, ax = new_figure()
    ax.plot(df.index, df["VIX"], color=GOLD, lw=1.4, label=f"VIX implicite (dernier {df['VIX'].iloc[-1]:.1f}%)")
    ax.plot(df.index, df["RV21"], color=BLUE, lw=1.1, alpha=0.8, label=f"Vol réalisée 21j (dernier {df['RV21'].iloc[-1]:.1f}%)")
    ax.fill_between(df.index, df["RV21"], df["VIX"], where=df["VIX"] >= df["RV21"], color=GREEN, alpha=0.14, label=f"VRP > 0 ({pct_pos:.0f}% du temps)")
    ax.set_title("Ch. 15 — Volatilité Implicite (VIX) vs Réalisée 21j sur S&P 500 (2020–2026)")
    ax.set_ylabel("Volatilité annualisée (%)")
    ax.legend(frameon=False, labelcolor=INK, fontsize=8.2)
    chart = save_chart(fig, 15)

    return {
        "chapter": 15,
        "title_fr": "Black-Scholes-Merton : Vérification EDP & Prime de Risque de Volatilité (VIX vs RV)",
        "title_en": "Black-Scholes-Merton: PDE Verification & S&P 500 Volatility Risk Premium",
        "data_date": str(df.index[-1])[:10],
        "source": "FRED (SP500, VIXCLS, DGS1)",
        "metrics": {
            "Call 6M ATM S&P 500": f"{V:.2f} pts (Δ={g['delta']:.3f}, Γ={g['gamma']*100:.4f})",
            "Résidu EDP BSM": f"{pde_residual:.2e} (identité exacte)",
            "VIX / RV 21j actuels": f"{df['VIX'].iloc[-1]:.2f}% / {df['RV21'].iloc[-1]:.2f}%",
            "VRP moyenne (2020–2026)": f"{avg_vrp:+.2f} pts ({pct_pos:.1f}% des jours > 0)",
        },
        "takeaway_fr": "Le VIX cote en moyenne au-dessus de la volatilité réalisée (prime d'assurance) : vendre de la vol encaisse ce portage mais expose aux chocs de queue.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
