"""Chapitre 01 — Introduction aux dérivés : couverture, spéculation et arbitrage sur EUR/USD (données FRED)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, bsm_price, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    eurusd = load_fred("EURUSD_FRED")
    sofr = load_fred("SOFR")
    estr = load_fred("ECB_ESTR")

    S0 = float(eurusd.iloc[-1])
    date_fx = str(eurusd.index[-1])[:10]
    r_usd = float(sofr.iloc[-1]) / 100.0
    r_eur = float(estr.iloc[-1]) / 100.0
    T = 0.5  # 6-month corporate receivable of EUR 10M

    # Realized 1Y vol on EUR/USD
    rets = np.log(eurusd / eurusd.shift(1)).dropna()
    sigma = float(rets.tail(252).std() * np.sqrt(252))

    # Covered Interest Parity forward & 6M ATM Put on EUR/USD (corporate hedging EUR->USD revenue)
    F_cip = S0 * np.exp((r_usd - r_eur) * T)
    put_prem = bsm_price(S0, F_cip, T, r_usd, sigma, q=r_eur, opt="put")
    notional_eur = 10_000_000.0

    # Arbitrage check: suppose a dealer quotes F_mkt = F_cip + 120 bps
    F_mispriced = F_cip * 1.012
    arb_profit_usd = notional_eur * (F_mispriced - F_cip) * np.exp(-r_usd * T)

    ST = np.linspace(S0 * 0.88, S0 * 1.12, 200)
    unhedged = notional_eur * ST / 1e6
    fwd_hedged = np.full_like(ST, notional_eur * F_cip / 1e6)
    opt_hedged = notional_eur * (np.maximum(ST, F_cip) - put_prem * np.exp(r_usd * T)) / 1e6

    fig, ax = new_figure()
    ax.plot(ST, unhedged, color=CORAL, ls="--", lw=1.6, label="Exposition nue (Unhedged)")
    ax.plot(ST, fwd_hedged, color=BLUE, lw=2.0, label=f"Forward EUR/USD 6M ({F_cip:.4f})")
    ax.plot(ST, opt_hedged, color=GOLD, lw=2.2, label=f"Put EUR/USD ATM (prime {put_prem/S0*100:.2f}%)")
    ax.axvline(S0, color=GREEN, ls=":", alpha=0.7, label=f"Spot {date_fx} = {S0:.4f}")
    ax.set_title("Ch. 01 — Couverture FX Corporate (10 M€ → USD) : Spot vs Forward vs Option")
    ax.set_xlabel("EUR/USD à maturité (6M)")
    ax.set_ylabel("Encaissement net (M$)")
    ax.legend(frameon=False, labelcolor=INK, fontsize=8.5)
    chart = save_chart(fig, 1)

    return {
        "chapter": 1,
        "title_fr": "Introduction : Couverture FX Corporate EUR/USD (Forward vs Option & Arbitrage)",
        "title_en": "Introduction: Corporate EUR/USD Hedging (Forward vs Option & Arbitrage)",
        "data_date": date_fx,
        "source": "FRED (DEXUSEU, SOFR, ECB €STR)",
        "metrics": {
            "EUR/USD Spot": f"{S0:.4f}",
            "SOFR / €STR": f"{r_usd*100:.2f}% / {r_eur*100:.2f}%",
            "Forward 6M CIP": f"{F_cip:.4f}",
            "Vol réalisée 1Y": f"{sigma*100:.2f}%",
            "Prime Put 6M ATM": f"{put_prem/S0*100:.2f}% ({put_prem*notional_eur/1e3:.0f} k$)",
            "Arbitrage si +120 pb": f"+{arb_profit_usd/1e3:.1f} k$ PV sans risque",
        },
        "takeaway_fr": "Le forward supprime 100 % du risque de baisse mais coupe la hausse ; l'option préserve le gain au prix d'une prime financée par la vol réalisée.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
