"""Chapitre 34 — Retour sur les swaps : Swap Amortissable, Step-Up, Equity Swap & Range Accrual structuré."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_treasury_curve, load_fred, bootstrap_zero_curve, bsm_price, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    date_str, mats, par_y = load_treasury_curve()
    z_t, z_r, _ = bootstrap_zero_curve(mats, par_y)

    # 1. Bullet vs Amortizing (linearly 100M -> 20M) vs Step-Up Swap (5Y semi-annual)
    t = np.arange(0.5, 5.5, 0.5)
    dfs = np.exp(-np.interp(t, z_t, z_r) * t)
    df_prev = np.exp(-np.interp(t - 0.5, z_t, z_r) * (t - 0.5))
    fwds = (df_prev / dfs - 1.0) / 0.5

    N_bullet = np.full_like(t, 100.0)
    N_amort = np.linspace(100.0, 20.0, len(t))
    N_accr = np.linspace(40.0, 100.0, len(t))  # Accreting (project finance construction ramp)

    def par_rate(N_vec):
        return float(np.sum(N_vec * 0.5 * fwds * dfs) / np.sum(N_vec * 0.5 * dfs))

    r_bullet = par_rate(N_bullet)
    r_amort = par_rate(N_amort)
    r_accr = par_rate(N_accr)

    # 2. 5Y Range Accrual Note: pays 7.0% coupon only on days where 3M SOFR stays inside [3.0%, 5.75%]
    # Priced via sum of digital caplet spreads (replication by tight call spreads)
    K_lo, K_hi = 0.030, 0.0575
    sig_r = 0.22
    eps = 0.0005
    probs_in = []
    for ti, Fi in zip(t, fwds):
        # Digital P(F_t > K) ~ (C(K-eps) - C(K+eps))/(2*eps) under Black-76
        p_above_lo = (bsm_price(Fi, K_lo - eps, ti, 0, sig_r, 0, "call") - bsm_price(Fi, K_lo + eps, ti, 0, sig_r, 0, "call")) / (2 * eps)
        p_above_hi = (bsm_price(Fi, K_hi - eps, ti, 0, sig_r, 0, "call") - bsm_price(Fi, K_hi + eps, ti, 0, sig_r, 0, "call")) / (2 * eps)
        probs_in.append(float(np.clip(p_above_lo - p_above_hi, 0.0, 1.0)))

    target_cpn = 0.070
    pv_range_leg = float(np.sum(0.5 * target_cpn * np.array(probs_in) * dfs))
    fair_range_cpn = (1.0 - float(dfs[-1])) / float(np.sum(0.5 * np.array(probs_in) * dfs))

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.step(t, N_bullet, where="mid", color=BLUE, lw=1.8, label=f"Bullet ({r_bullet*100:.2f}%)")
    ax1.step(t, N_amort, where="mid", color=GOLD, lw=2.2, label=f"Amortissable ({r_amort*100:.2f}%)")
    ax1.step(t, N_accr, where="mid", color=GREEN, lw=2.0, label=f"Accreting ({r_accr*100:.2f}%)")
    ax1.set_title("Profils de Nominal & Taux Fixes Équitables")
    ax1.set_xlabel("Maturité (années)")
    ax1.set_ylabel("Nominal (M$)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    ax2.bar(t, np.array(probs_in) * 100, width=0.34, color=GOLD, alpha=0.88)
    ax2.set_ylim(0, 100)
    ax2.set_title(f"Range Accrual [3,0%–5,75%] · Coupon équitable {fair_range_cpn*100:.2f}%")
    ax2.set_xlabel("Semestre (années)")
    ax2.set_ylabel("Probabilité Q dans le corridor (%)")
    chart = save_chart(fig, 34)

    return {
        "chapter": 34,
        "title_fr": "Swaps Non-Standard : Amortissable, Accreting & Range Accrual Structuré",
        "title_en": "Swaps Revisited: Amortizing, Accreting & Digital Range Accrual Structuring",
        "data_date": date_str,
        "source": "U.S. Dept. of the Treasury Daily Par Yield Curve",
        "metrics": {
            "Taux par Bullet / Amortissable / Accreting": f"{r_bullet*100:.3f}% / {r_amort*100:.3f}% / {r_accr*100:.3f}%",
            "Écart Amortissable vs Bullet": f"{(r_amort-r_bullet)*1e4:+.1f} pb (pente courbe)",
            "Range Accrual [3,0%–5,75%]": f"Prob. moyenne corridor {np.mean(probs_in)*100:.1f}%",
            "Coupon Range Accrual équitable": f"{fair_range_cpn*100:.2f}% (+{(fair_range_cpn-r_bullet)*1e4:.0f} pb vs swap)",
        },
        "takeaway_fr": "Un swap amortissable pondère davantage les maturités courtes (taux plus bas en courbe croissante) ; le Range Accrual vend de la volatilité digitale pour booster le coupon client.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
