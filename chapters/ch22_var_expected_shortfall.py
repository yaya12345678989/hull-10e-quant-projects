"""Chapitre 22 — VaR & Expected Shortfall (FRTB) : Portefeuille Multi-Actifs 10 M$ (S&P 500, NASDAQ, Nikkei, EUR/USD, WTI)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from scipy.stats import norm
from quant_core import load_fred, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    assets = {
        "SP500": load_fred("SP500_FRED"),
        "NASDAQ": load_fred("NASDAQ"),
        "NIKKEI": load_fred("NIKKEI"),
        "EURUSD": load_fred("EURUSD_FRED"),
        "WTI": load_fred("WTI_SPOT"),
    }
    df = pd.concat(assets, axis=1).ffill().dropna()
    rets = df.pct_change().dropna()
    weights = np.array([0.35, 0.25, 0.15, 0.15, 0.10])
    notional = 10_000_000.0
    port_ret = rets.values @ weights
    pnl = port_ret * notional

    # Historical VaR 99% & FRTB ES 97.5% (1-day and 10-day sqrt(10))
    var99_hist = float(-np.percentile(pnl, 1.0))
    es975_hist = float(-pnl[pnl <= np.percentile(pnl, 2.5)].mean())

    # Parametric Normal VaR 99% & ES 97.5%
    mu, sd = float(pnl.mean()), float(pnl.std(ddof=1))
    var99_norm = -(mu - norm.ppf(0.99) * sd)
    es975_norm = -(mu - sd * norm.pdf(norm.ppf(0.975)) / 0.025)

    # Monte Carlo Correlated (Cholesky) 50,000 draws
    rng = np.random.default_rng(22)
    cov = np.cov(rets.values.T)
    L = np.linalg.cholesky(cov)
    sim_rets = (rng.standard_normal((50000, len(weights))) @ L.T) @ weights * notional
    var99_mc = float(-np.percentile(sim_rets, 1.0))

    # Kupiec Backtest over trailing 250 trading days using rolling 250d Historical VaR 99%
    roll_var = pd.Series(pnl, index=rets.index).rolling(250).quantile(0.01).shift(1).dropna()
    aligned_pnl = pd.Series(pnl, index=rets.index).loc[roll_var.index]
    tail_250 = aligned_pnl.tail(250)
    var_250 = roll_var.tail(250)
    exceptions = int((tail_250 < var_250).sum())
    basel_zone = "Verte (0–4)" if exceptions <= 4 else ("Jaune (5–9)" if exceptions <= 9 else "Rouge (10+)")

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.hist(pnl / 1e3, bins=70, color=BLUE, alpha=0.55, density=True, label="P&L quotidien réel (k$)")
    ax1.axvline(-var99_hist / 1e3, color=GOLD, lw=2.0, label=f"VaR 99% Hist ({var99_hist/1e3:.0f} k$)")
    ax1.axvline(-es975_hist / 1e3, color=CORAL, ls="--", lw=2.0, label=f"ES 97,5% FRTB ({es975_hist/1e3:.0f} k$)")
    ax1.axvline(-var99_norm / 1e3, color=GREEN, ls=":", lw=1.8, label=f"VaR 99% Normale ({var99_norm/1e3:.0f} k$)")
    ax1.set_title("Distribution P&L Portefeuille 10 M$ (2020–2026)")
    ax1.set_xlabel("P&L journalier (k$)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=7.6)

    ax2.plot(tail_250.index, tail_250 / 1e3, color=BLUE, lw=0.9, label="P&L quotidien")
    ax2.plot(var_250.index, var_250 / 1e3, color=GOLD, lw=1.6, label="-VaR 99% glissante")
    exc = tail_250[tail_250 < var_250]
    ax2.scatter(exc.index, exc / 1e3, color=CORAL, s=26, zorder=5, label=f"Exceptions ({exceptions}/250)")
    ax2.set_title(f"Backtest Bâle 250j — Zone {basel_zone}")
    ax2.set_ylabel("P&L (k$)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=7.8)
    chart = save_chart(fig, 22)

    return {
        "chapter": 22,
        "title_fr": "VaR & Expected Shortfall (FRTB) : Portefeuille Multi-Actifs 10 M$ & Backtest Bâle",
        "title_en": "Value at Risk & FRTB Expected Shortfall: $10M Multi-Asset Portfolio Backtest",
        "data_date": str(rets.index[-1])[:10],
        "source": "FRED (SP500, NASDAQ, NIKKEI, EURUSD, WTI)",
        "metrics": {
            "VaR 99% 1j (Hist vs Normale)": f"{var99_hist/1e3:.0f} k$ vs {var99_norm/1e3:.0f} k$",
            "ES 97,5% 1j FRTB (Hist)": f"{es975_hist/1e3:.0f} k$ (10j : {es975_hist*np.sqrt(10)/1e3:.0f} k$)",
            "VaR 99% 1j Monte Carlo": f"{var99_mc/1e3:.0f} k$",
            "Backtest Bâle (250 séances)": f"{exceptions} exceptions → Zone {basel_zone}",
        },
        "takeaway_fr": "La VaR historique dépasse nettement la VaR gaussienne à cause des queues épaisses ; l'Expected Shortfall 97,5 % (norme FRTB) capture la sévérité au-delà du quantile.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
