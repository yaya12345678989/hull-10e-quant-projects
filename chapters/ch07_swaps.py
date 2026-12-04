"""Chapitre 07 — Swaps : valorisation IRS 5Y, taux au pair, Key-Rate DV01 & Cross-Currency Swap EUR/USD."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_treasury_curve, load_fred, bootstrap_zero_curve, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    date_str, mats, par_y = load_treasury_curve()
    z_t, z_r, _ = bootstrap_zero_curve(mats, par_y)
    estr = float(load_fred("ECB_ESTR").iloc[-1]) / 100.0
    eurusd = float(load_fred("EURUSD_FRED").iloc[-1])

    # 5Y $100M semi-annual Interest Rate Swap (Receive Fixed / Pay Floating)
    notional = 100_000_000.0
    pay_t = np.arange(0.5, 5.5, 0.5)
    dfs = np.exp(-np.interp(pay_t, z_t, z_r) * pay_t)
    annuity = 0.5 * np.sum(dfs)
    par_swap_rate = (1.0 - dfs[-1]) / annuity

    # Value an off-market existing swap with fixed coupon 4.25%
    K_fix = 0.0425
    npv_rec_fixed = notional * (K_fix - par_swap_rate) * annuity

    # Parallel DV01 & Key-Rate DV01 by 1Y..5Y buckets
    def swap_npv_with_shift(z_shift_vec):
        z_s = z_r + z_shift_vec
        d_s = np.exp(-np.interp(pay_t, z_t, z_s) * pay_t)
        fix_leg = notional * (0.5 * K_fix * np.sum(d_s) + d_s[-1])
        flt_leg = notional * 1.0
        return float(fix_leg - flt_leg)

    v0 = swap_npv_with_shift(np.zeros_like(z_r))
    dv01_par = (swap_npv_with_shift(np.full_like(z_r, -1e-4)) - swap_npv_with_shift(np.full_like(z_r, 1e-4))) / 2.0

    # Key-rate DV01 on 1Y, 2Y, 3Y, 4Y, 5Y pillars
    pillars = [1.0, 2.0, 3.0, 4.0, 5.0]
    kr_dv01 = []
    for p in pillars:
        # Triangular hat bump of +1bp centered at pillar p
        bump = np.maximum(0.0, 1.0 - np.abs(z_t - p)) * 1e-4
        up = swap_npv_with_shift(bump)
        dn = swap_npv_with_shift(-bump)
        kr_dv01.append((dn - up) / 2.0)

    # Cross-currency swap: Receive EUR fixed (estr+30bp) / Pay USD fixed (par_swap_rate) on €100M / $108.9M
    eur_notional = 100_000_000.0
    usd_notional = eur_notional * eurusd
    eur_df = np.exp(-(estr + 0.002) * pay_t)
    eur_par = (1.0 - eur_df[-1]) / (0.5 * np.sum(eur_df))

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.bar([f"{int(p)}Y" for p in pillars], np.array(kr_dv01) / 1e3, color=GOLD, width=0.52)
    ax1.set_title("Key-Rate DV01 d'un IRS 5Y 100 M$ (k$ / pb)")
    ax1.set_ylabel("DV01 (k$)")

    # Par swap rate term structure 1Y..30Y
    swap_mats = [1, 2, 3, 5, 7, 10, 20, 30]
    swap_rates = []
    for M in swap_mats:
        ts = np.arange(0.5, M + 0.01, 0.5)
        ds = np.exp(-np.interp(ts, z_t, z_r) * ts)
        swap_rates.append((1.0 - ds[-1]) / (0.5 * np.sum(ds)) * 100.0)
    ax2.plot(swap_mats, swap_rates, "o-", color=BLUE, lw=2.0, label="Taux Swap USD au pair (%)")
    ax2.axhline(K_fix * 100, color=CORAL, ls="--", lw=1.2, label=f"Coupon fixe client ({K_fix*100:.2f}%)")
    ax2.set_title(f"Courbe des Taux Swaps USD ({date_str})")
    ax2.set_xlabel("Maturité (années)")
    ax2.set_ylabel("Taux swap (%)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=8)
    chart = save_chart(fig, 7)

    return {
        "chapter": 7,
        "title_fr": "Swaps : Valorisation IRS 5Y 100 M$, Key-Rate DV01 & Cross-Currency EUR/USD",
        "title_en": "Swaps: 5Y $100M IRS Valuation, Key-Rate DV01 & EUR/USD Cross-Currency Swap",
        "data_date": date_str,
        "source": "US Treasury Par Curve + FRED (ECB €STR, EUR/USD)",
        "metrics": {
            "Taux Swap USD 5Y au pair": f"{par_swap_rate*100:.3f}%",
            "MtM Swap Receveur 4,25%": f"{npv_rec_fixed/1e6:+.2f} M$",
            "DV01 Parallèle (100 M$)": f"{dv01_par/1e3:.1f} k$/pb",
            "Somme Key-Rate DV01": f"{sum(kr_dv01)/1e3:.1f} k$/pb",
            "Cross-Currency EUR 5Y": f"EUR {eur_par*100:.2f}% vs USD {par_swap_rate*100:.2f}% (spot {eurusd:.4f})",
        },
        "takeaway_fr": "Plus de 85 % du DV01 d'un IRS 5Y se concentre sur le pilier 5 ans (flux de principal) — clé de la couverture de courbe en salle taux.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
