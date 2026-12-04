"""Chapitre 19 — Les Grecques : Backtest de Delta-Hedging dynamique & attribution Gamma-Thêta sur S&P 500 réel."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, bsm_price, bsm_greeks, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    sp = load_fred("SP500_FRED").tail(64)  # Real 3-month trading window (~63 business days)
    vix = load_fred("VIX").reindex(sp.index).ffill()
    r = float(load_fred("DGS3MO").iloc[-1]) / 100.0
    q = 0.0135

    prices = sp.values
    dates = sp.index
    S0 = float(prices[0])
    K = S0
    sig_imp = float(vix.iloc[0]) / 100.0
    n_days = len(prices) - 1
    T0 = n_days / 252.0

    # Dealer sells 100 ATM 3M calls at implied vol sig_imp and delta-hedges daily vs weekly
    def backtest(rebal_every=1):
        V0 = bsm_price(S0, K, T0, r, sig_imp, q, "call")
        g0 = bsm_greeks(S0, K, T0, r, sig_imp, q, "call")
        delta = g0["delta"]
        cash = V0 - delta * S0  # Receive premium, buy delta shares
        pnl_series = [0.0]
        gamma_theta_cum = [0.0]

        for i in range(1, len(prices)):
            dt = 1.0 / 252.0
            S_prev, S_cur = float(prices[i - 1]), float(prices[i])
            T_rem = max((n_days - i) / 252.0, 1e-6)
            cash *= np.exp(r * dt)
            cash += delta * S_prev * q * dt  # dividend received on hedge

            # Gamma-Theta attribution over step (short option: -0.5*Gamma*(dS^2 - sig^2*S^2*dt))
            g_prev = bsm_greeks(S_prev, K, max(T_rem + dt, 1e-5), r, sig_imp, q, "call")
            dS = S_cur - S_prev
            gt_step = -0.5 * g_prev["gamma"] * (dS ** 2 - (sig_imp * S_prev) ** 2 * dt)
            gamma_theta_cum.append(gamma_theta_cum[-1] + gt_step)

            V_cur = bsm_price(S_cur, K, T_rem, r, sig_imp, q, "call") if i < n_days else max(S_cur - K, 0.0)
            mtm_pnl = cash + delta * S_cur - V_cur
            pnl_series.append(mtm_pnl)

            if i < n_days and (i % rebal_every == 0):
                new_delta = bsm_greeks(S_cur, K, T_rem, r, sig_imp, q, "call")["delta"]
                cash -= (new_delta - delta) * S_cur
                delta = new_delta

        return np.array(pnl_series), np.array(gamma_theta_cum), V0

    pnl_daily, gt_daily, V0 = backtest(rebal_every=1)
    pnl_weekly, _, _ = backtest(rebal_every=5)
    rv_window = float(np.log(sp / sp.shift(1)).dropna().std() * np.sqrt(252))

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(dates, pnl_daily, color=GOLD, lw=2.2, label=f"P&L Delta-Hedge Quotidien ({pnl_daily[-1]:+.1f} pts)")
    ax1.plot(dates, gt_daily, color=GREEN, ls="--", lw=1.6, label="Attribution théorique -½Γ(ΔS² - σ²S²dt)")
    ax1.plot(dates, pnl_weekly, color=CORAL, lw=1.4, alpha=0.85, label=f"Hedge Hebdomadaire ({pnl_weekly[-1]:+.1f} pts)")
    ax1.axhline(0, color=INK, lw=0.6, alpha=0.4)
    ax1.set_title("Backtest Delta-Hedging Short Call 3M S&P 500")
    ax1.set_ylabel("P&L cumulé (pts d'indice)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=7.6)

    # Greek profile across Spot
    s_grid = np.linspace(S0 * 0.85, S0 * 1.15, 100)
    gammas = [bsm_greeks(s, K, 0.25, r, sig_imp, q, "call")["gamma"] * 100 for s in s_grid]
    vegas = [bsm_greeks(s, K, 0.25, r, sig_imp, q, "call")["vega"] / 100 for s in s_grid]
    ax2.plot(s_grid, gammas, color=BLUE, lw=2.0, label="Gamma (×100)")
    ax2_t = ax2.twinx()
    ax2_t.plot(s_grid, vegas, color=GOLD, lw=2.0, ls="--", label="Vega (pts / +1% vol)")
    ax2_t.tick_params(colors=GOLD, labelsize=8.5)
    ax2.set_title("Profils Gamma & Vega (3M ATM)")
    ax2.set_xlabel("Spot S&P 500")
    ax2.set_ylabel("Gamma ×100", color=BLUE)
    ax2_t.set_ylabel("Vega", color=GOLD)
    chart = save_chart(fig, 19)

    return {
        "chapter": 19,
        "title_fr": "Les Grecques : Backtest Delta-Hedging & Attribution Gamma-Thêta sur S&P 500 Réel",
        "title_en": "The Greek Letters: Real S&P 500 Delta-Hedging Backtest & Gamma-Theta Attribution",
        "data_date": str(dates[-1])[:10],
        "source": f"FRED (SP500, VIXCLS : {str(dates[0])[:10]} → {str(dates[-1])[:10]})",
        "metrics": {
            "Vol vendue (VIX) vs Vol réalisée": f"{sig_imp*100:.2f}% vs {rv_window*100:.2f}%",
            "Prime Call 3M ATM encaissée": f"{V0:.1f} pts",
            "P&L final Hedge Quotidien": f"{pnl_daily[-1]:+.1f} pts ({pnl_daily[-1]/V0*100:+.1f}% prime)",
            "Attribution -½Γ(ΔS²-σ²S²dt)": f"{gt_daily[-1]:+.1f} pts",
            "P&L final Hedge Hebdomadaire": f"{pnl_weekly[-1]:+.1f} pts",
        },
        "takeaway_fr": "Le P&L réel d'un book couvert en delta suit presque exactement l'intégrale Gamma-Thêta : vendre de la vol au-dessus de la réalisée génère un portage positif net.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
