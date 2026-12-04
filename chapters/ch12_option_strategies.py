"""Chapitre 12 — Stratégies d'options : Bull Spread, Butterfly, Straddle, Collar & Iron Condor sur S&P 500."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, bsm_price, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, PURPLE, INK


def run():
    sp = load_fred("SP500_FRED")
    vix = load_fred("VIX")
    r = float(load_fred("DGS6MO").iloc[-1]) / 100.0
    S0 = float(sp.iloc[-1])
    sig = float(vix.iloc[-1]) / 100.0
    q = 0.0135
    T = 0.5
    date_str = str(sp.index[-1])[:10]

    ST = np.linspace(S0 * 0.80, S0 * 1.20, 200)
    K1, K_atm, K2 = S0 * 0.94, S0, S0 * 1.06

    def c(k): return bsm_price(S0, k, T, r, sig, q, "call")
    def p(k): return bsm_price(S0, k, T, r, sig, q, "put")

    # 1. Bull Call Spread (Long ATM, Short +6%)
    bull_cost = c(K_atm) - c(K2)
    bull_pnl = (np.maximum(ST - K_atm, 0) - np.maximum(ST - K2, 0)) - bull_cost

    # 2. Long Butterfly (Long -6%, Short 2x ATM, Long +6%)
    bfly_cost = c(K1) - 2 * c(K_atm) + c(K2)
    bfly_pnl = (np.maximum(ST - K1, 0) - 2 * np.maximum(ST - K_atm, 0) + np.maximum(ST - K2, 0)) - bfly_cost

    # 3. Long Straddle (Long ATM Call + Long ATM Put)
    strad_cost = c(K_atm) + p(K_atm)
    strad_pnl = (np.maximum(ST - K_atm, 0) + np.maximum(K_atm - ST, 0)) - strad_cost

    # 4. Zero-Cost-like Collar (Long Stock + Long Put -6% + Short Call +6%)
    collar_net = p(K1) - c(K2)
    collar_pnl = (ST - S0) + np.maximum(K1 - ST, 0) - np.maximum(ST - K2, 0) - collar_net

    fig, axes = new_figure(figsize=(9.8, 5.4), nrows=2, ncols=2)
    panels = [
        (axes[0, 0], bull_pnl, GOLD, f"Bull Call Spread (coût {bull_cost/S0*100:.2f}%)"),
        (axes[0, 1], bfly_pnl, BLUE, f"Butterfly ±6% (coût {bfly_cost/S0*100:.2f}%)"),
        (axes[1, 0], strad_pnl, CORAL, f"Long Straddle ATM (BE ±{strad_cost/S0*100:.1f}%)"),
        (axes[1, 1], collar_pnl, GREEN, f"Collar ±6% (net {collar_net/S0*100:+.2f}%)"),
    ]
    for ax, pnl, col, title in panels:
        ax.plot(ST / S0 * 100 - 100, pnl / S0 * 100, color=col, lw=2.0)
        ax.axhline(0, color=INK, lw=0.6, alpha=0.45)
        ax.axvline(0, color=INK, lw=0.6, ls=":", alpha=0.35)
        ax.set_title(title, fontsize=9.5)
        ax.set_xlabel("Perf. S&P 500 (%)")
        ax.set_ylabel("P&L (% Spot)")
    chart = save_chart(fig, 12)

    return {
        "chapter": 12,
        "title_fr": "Stratégies d'Options : Structuration Bull Spread, Butterfly, Straddle & Collar",
        "title_en": "Trading Strategies: Bull Spread, Butterfly, Straddle & Zero-Cost Collar",
        "data_date": date_str,
        "source": "FRED (SP500, VIXCLS, DGS6MO)",
        "metrics": {
            "Bull Call Spread (0/+6%)": f"Coût {bull_cost/S0*100:.2f}% · Gain max {(K2-K_atm-bull_cost)/S0*100:.2f}%",
            "Butterfly (±6%)": f"Coût {bfly_cost/S0*100:.2f}% · Ratio gain/coût {(K_atm-K1-bfly_cost)/bfly_cost:.1f}x",
            "Straddle ATM 6M": f"Coût {strad_cost/S0*100:.2f}% · Breakeven ±{strad_cost/S0*100:.1f}%",
            "Collar (±6%)": f"Flux net {collar_net/S0*100:+.2f}% (quasi zero-cost)",
        },
        "takeaway_fr": "Le collar permet à un institutionnel de protéger 94 % de son portefeuille actions en finançant le put par la vente de hausse au-delà de +6 %.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
