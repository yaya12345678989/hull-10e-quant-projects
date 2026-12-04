"""Chapitre 05 — Prix forward et futures : Cost-of-Carry (S&P 500, EUR/USD, USD/JPY) & Convenience Yield énergie."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, load_treasury_curve, bootstrap_zero_curve, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    date_str, mats, par_y = load_treasury_curve()
    z_t, z_r, _ = bootstrap_zero_curve(mats, par_y)
    sp = load_fred("SP500_FRED")
    eurusd = load_fred("EURUSD_FRED")
    estr = float(load_fred("ECB_ESTR").iloc[-1]) / 100.0
    wti = load_fred("WTI_SPOT")
    brent = load_fred("BRENT_SPOT")

    S_sp = float(sp.iloc[-1])
    q_sp = 0.0135  # Historical S&P 500 dividend yield
    S_fx = float(eurusd.iloc[-1])

    tenors = np.array([0.25, 0.5, 1.0, 2.0, 3.0, 5.0])
    r_usd = np.interp(tenors, z_t, z_r)
    f_sp = S_sp * np.exp((r_usd - q_sp) * tenors)
    f_fx = S_fx * np.exp((r_usd - estr) * tenors)
    fx_pts = (f_fx - S_fx) * 1e4  # forward points in pips

    # Implied convenience yield vs storage cost u=1.5% on WTI across backwardation/contango scenarios
    r_1y = float(np.interp(1.0, z_t, z_r))
    u_stor = 0.015
    S_wti = float(wti.iloc[-1])
    # Historical spread Brent-WTI & implied convenience yield grid
    f_ratios = np.linspace(0.90, 1.08, 60)
    y_conv = (r_1y + u_stor) - np.log(f_ratios)  # F = S * exp((r + u - y)*T)

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(tenors, fx_pts, "o-", color=GOLD, lw=2.0, label="Points forward EUR/USD (pips)")
    ax1.axhline(0, color=INK, lw=0.6, alpha=0.4)
    ax1.set_title(f"Courbe Forward EUR/USD (Spot {S_fx:.4f}, €STR {estr*100:.2f}%)")
    ax1.set_xlabel("Maturité (années)")
    ax1.set_ylabel("Points de terme (pips)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8.5)

    ax2.plot((f_ratios - 1) * 100, y_conv * 100, color=GREEN, lw=2.0, label="Convenience yield implicite y")
    ax2.axvline(0, color=CORAL, ls="--", lw=1.0, label="Déport ← | → Report")
    ax2.set_title(f"WTI (${S_wti:.2f}) : Convenience Yield vs Pente 1Y")
    ax2.set_xlabel("Pente F(1Y)/S0 - 1 (%)")
    ax2.set_ylabel("Convenience yield annuel (%)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=8.5)
    chart = save_chart(fig, 5)

    return {
        "chapter": 5,
        "title_fr": "Prix Forward & Futures : Cost-of-Carry (S&P 500, EUR/USD) & Convenience Yield",
        "title_en": "Forward & Futures Pricing: Cost-of-Carry & Commodity Convenience Yield",
        "data_date": date_str,
        "source": "FRED (SP500, DEXUSEU, ECB €STR, WTI) + US Treasury",
        "metrics": {
            "S&P 500 Spot → Fwd 1Y": f"{S_sp:.2f} → {f_sp[2]:.2f} (+{(f_sp[2]/S_sp-1)*100:.2f}%)",
            "EUR/USD Spot → Fwd 1Y": f"{S_fx:.4f} → {f_fx[2]:.4f} ({fx_pts[2]:+.0f} pips)",
            "EUR/USD Fwd 5Y": f"{f_fx[-1]:.4f} ({fx_pts[-1]:+.0f} pips)",
            "Différentiel USD–EUR 1Y": f"{(r_usd[2]-estr)*100:+.2f}%",
            "WTI / Brent Spot": f"${S_wti:.2f} / ${float(brent.iloc[-1]):.2f}",
        },
        "takeaway_fr": "Le différentiel de taux USD–EUR explique l'intégralité des points de terme EUR/USD ; en commodités, le déport révèle un convenience yield positif.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
