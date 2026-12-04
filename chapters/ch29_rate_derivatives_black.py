"""Chapitre 29 — Dérivés de taux standard : Caps, Floors & Swaptions Européennes (Modèle de Black-76 sur courbe US)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from scipy.stats import norm
from quant_core import load_treasury_curve, bootstrap_zero_curve, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def black_caplet(F, K, T_reset, delta, df_pay, sigma, is_cap=True):
    s = sigma * np.sqrt(T_reset)
    d1 = (np.log(F / K) + 0.5 * s * s) / s
    d2 = d1 - s
    if is_cap:
        return float(df_pay * delta * (F * norm.cdf(d1) - K * norm.cdf(d2)))
    return float(df_pay * delta * (K * norm.cdf(-d2) - F * norm.cdf(-d1)))


def run():
    date_str, mats, par_y = load_treasury_curve()
    z_t, z_r, _ = bootstrap_zero_curve(mats, par_y)

    # 5Y Quarterly Cap & Floor on $100M notional (20 caplets, skipping first known period)
    notional = 100_000_000.0
    dt = 0.25
    sig_cap = 0.22  # 22% lognormal Black rate volatility
    pay_times = np.arange(0.5, 5.01, dt)
    dfs_start = np.exp(-np.interp(pay_times - dt, z_t, z_r) * (pay_times - dt))
    dfs_end = np.exp(-np.interp(pay_times, z_t, z_r) * pay_times)
    fwds = (dfs_start / dfs_end - 1.0) / dt

    # Par swap rate over cap horizon for Cap - Floor = Swap parity verification
    par_k = float(np.sum(dfs_end * dt * fwds) / np.sum(dfs_end * dt))

    strikes = np.linspace(0.035, 0.065, 13)
    cap_prices, floor_prices = [], []
    for K in strikes:
        c_val = notional * sum(black_caplet(F, K, t - dt, dt, df, sig_cap, True) for F, t, df in zip(fwds, pay_times, dfs_end))
        f_val = notional * sum(black_caplet(F, K, t - dt, dt, df, sig_cap, False) for F, t, df in zip(fwds, pay_times, dfs_end))
        cap_prices.append(c_val)
        floor_prices.append(f_val)

    # Verify Cap - Floor = Payer Swap at K = par_k (should be ~0)
    cap_atm = notional * sum(black_caplet(F, par_k, t - dt, dt, df, sig_cap, True) for F, t, df in zip(fwds, pay_times, dfs_end))
    flr_atm = notional * sum(black_caplet(F, par_k, t - dt, dt, df, sig_cap, False) for F, t, df in zip(fwds, pay_times, dfs_end))
    parity_err = abs(cap_atm - flr_atm)

    # 2Y into 5Y European Payer Swaption (Black's Formula)
    T_opt = 2.0
    sw_t = np.arange(2.5, 7.01, 0.5)
    sw_dfs = np.exp(-np.interp(sw_t, z_t, z_r) * sw_t)
    df_start_sw = float(np.exp(-np.interp(T_opt, z_t, z_r) * T_opt))
    ann_2y5y = 0.5 * float(np.sum(sw_dfs))
    fwd_sw_2y5y = (df_start_sw - float(sw_dfs[-1])) / ann_2y5y
    sig_sw = 0.20
    s_sw = sig_sw * np.sqrt(T_opt)
    d1_sw = 0.5 * s_sw
    swaption_2y5y = notional * ann_2y5y * fwd_sw_2y5y * (norm.cdf(d1_sw) - norm.cdf(-d1_sw))

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(strikes * 100, np.array(cap_prices) / 1e6, "o-", color=GOLD, lw=2.2, label="Cap 5Y (100 M$)")
    ax1.plot(strikes * 100, np.array(floor_prices) / 1e6, "s--", color=BLUE, lw=2.0, label="Floor 5Y (100 M$)")
    ax1.axvline(par_k * 100, color=GREEN, ls=":", lw=1.3, label=f"Taux ATM ({par_k*100:.2f}%)")
    ax1.set_title("Cap & Floor 5Y (Black-76, σ=22%)")
    ax1.set_xlabel("Strike (%)")
    ax1.set_ylabel("Prime (M$)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    # Individual ATM caplet values across maturity
    cplets = [notional * black_caplet(F, par_k, t - dt, dt, df, sig_cap, True) / 1e3 for F, t, df in zip(fwds, pay_times, dfs_end)]
    ax2.bar(pay_times, cplets, width=0.18, color=GOLD, alpha=0.88)
    ax2.set_title("Décomposition par Caplet Trimestriel ATM (k$)")
    ax2.set_xlabel("Date de paiement (années)")
    ax2.set_ylabel("Valeur caplet (k$)")
    chart = save_chart(fig, 29)

    return {
        "chapter": 29,
        "title_fr": "Dérivés de Taux (Black-76) : Caps, Floors 5Y & Swaption Européenne 2Y×5Y",
        "title_en": "Interest Rate Derivatives: Black-76 5Y Caps/Floors & 2Y×5Y Swaption",
        "data_date": date_str,
        "source": "U.S. Dept. of the Treasury Daily Par Yield Curve",
        "metrics": {
            "Cap / Floor 5Y ATM (100 M$)": f"{cap_atm/1e6:.2f} M$ (K={par_k*100:.2f}%)",
            "Parité Cap − Floor = Swap": f"Écart = ${parity_err:.2e} (exacte)",
            "Taux Swap Forward 2Y×5Y": f"{fwd_sw_2y5y*100:.3f}%",
            "Swaption Payer 2Y×5Y ATM (100 M$)": f"{swaption_2y5y/1e6:.2f} M$ ({swaption_2y5y/notional*1e4:.0f} pb upfront)",
        },
        "takeaway_fr": "Le Cap protège un emprunteur à taux variable contre la hausse des taux (plafond), tandis que la Swaption 2Y×5Y vend la protection sur la courbe future à des trésoriers ou assureurs.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
