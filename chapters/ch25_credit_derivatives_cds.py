"""Chapitre 25 — Dérivés de crédit : Pricer CDS 5Y (CS01, Upfront) & Tranches CDO Copule Gaussienne."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from scipy.stats import norm
from quant_core import load_fred, load_treasury_curve, bootstrap_zero_curve, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def price_cds(notional, T, hazard, z_t, z_r, recovery=0.40, running_coupon=0.01):
    """Quarterly CDS valuation: PV(Protection Leg) vs PV(Premium Leg + Accrual on Default)."""
    dt = 0.25
    times = np.arange(dt, T + 1e-9, dt)
    dfs = np.exp(-np.interp(times, z_t, z_r) * times)
    surv = np.exp(-hazard * times)
    surv_prev = np.exp(-hazard * (times - dt))
    dp = surv_prev - surv
    prot_pv = notional * (1.0 - recovery) * np.sum(dfs * dp)
    # Premium paid on surviving notional + half-period accrual on default
    rpv01 = np.sum(dfs * dt * (surv + 0.5 * dp))
    prem_pv = notional * running_coupon * rpv01
    par_spread = prot_pv / (notional * rpv01)
    upfront = prot_pv - prem_pv
    return float(par_spread), float(upfront), float(notional * rpv01 * 1e-4)


def run():
    date_str, mats, par_y = load_treasury_curve()
    z_t, z_r, _ = bootstrap_zero_curve(mats, par_y)
    bbb_oas = float(load_fred("BBB_OAS").iloc[-1]) / 100.0
    hy_oas = float(load_fred("HY_OAS").iloc[-1]) / 100.0

    R = 0.40
    # 5Y $10M CDS on BBB corporate (100 bps standard running coupon) & HY corporate (500 bps standard coupon)
    par_bbb, up_bbb, cs01_bbb = price_cds(10_000_000, 5.0, bbb_oas / (1 - R), z_t, z_r, R, running_coupon=0.01)
    par_hy, up_hy, cs01_hy = price_cds(10_000_000, 5.0, hy_oas / (1 - R), z_t, z_r, R, running_coupon=0.05)

    # Synthetic CDO (iTraxx/CDX-style 5Y) tranche spreads vs base correlation rho (0.05 .. 0.65)
    rhos = np.linspace(0.05, 0.65, 19)
    pd5 = 1.0 - np.exp(-(bbb_oas / (1 - R)) * 5.0)
    thresh = norm.ppf(pd5)
    # Gauss-Hermite / fine grid integration over common market factor M
    m_grid = np.linspace(-5.0, 5.0, 401)
    dm = m_grid[1] - m_grid[0]
    w_m = norm.pdf(m_grid) * dm
    tranches = [("Equity 0–3%", 0.0, 0.03, CORAL), ("Mezz 3–7%", 0.03, 0.07, GOLD), ("Senior 7–15%", 0.07, 0.15, BLUE)]
    tr_spreads = {name: [] for name, _, _, _ in tranches}

    for rho in rhos:
        cond_pd = norm.cdf((thresh - np.sqrt(rho) * m_grid) / np.sqrt(1.0 - rho))
        pool_loss = cond_pd * (1.0 - R)
        for name, att, det, _ in tranches:
            tl = np.clip((pool_loss - att) / (det - att), 0.0, 1.0)
            el = float(np.sum(w_m * tl))
            # Annualized fair spread approximation: EL / (annuity ~ 4.4Y)
            tr_spreads[name].append((el / 4.4) * 1e4)

    fig, ax = new_figure()
    for name, _, _, col in tranches:
        ax.plot(rhos * 100, tr_spreads[name], lw=2.2, color=col, label=name)
    ax.set_title("Ch. 25 — Sensibilité des Tranches CDO (5Y, pool BBB) à la Corrélation ρ")
    ax.set_xlabel("Corrélation copule gaussienne ρ (%)")
    ax.set_ylabel("Spread annuel équitable (pb)")
    ax.legend(frameon=False, labelcolor=INK, fontsize=8.5)
    chart = save_chart(fig, 25)

    return {
        "chapter": 25,
        "title_fr": "Dérivés de Crédit : Pricer CDS 5Y (CS01, Upfront) & Tranches CDO Copule",
        "title_en": "Credit Derivatives: 5Y CDS Pricer (CS01, Upfront) & Gaussian Copula CDO Tranches",
        "data_date": date_str,
        "source": "US Treasury Curve + FRED (ICE BofA BBB & HY OAS)",
        "metrics": {
            "CDS 5Y BBB (10 M$, cpn 100 pb)": f"Par {par_bbb*1e4:.0f} pb · Upfront {up_bbb/1e3:+.1f} k$ · CS01 {cs01_bbb:,.0f} $/pb",
            "CDS 5Y HY (10 M$, cpn 500 pb)": f"Par {par_hy*1e4:.0f} pb · Upfront {up_hy/1e3:+.1f} k$ · CS01 {cs01_hy:,.0f} $/pb",
            "CDO Equity 0–3% (ρ=15% → 55%)": f"{tr_spreads['Equity 0–3%'][3]:.0f} → {tr_spreads['Equity 0–3%'][-4]:.0f} pb",
            "CDO Senior 7–15% (ρ=15% → 55%)": f"{tr_spreads['Senior 7–15%'][3]:.1f} → {tr_spreads['Senior 7–15%'][-4]:.1f} pb",
        },
        "takeaway_fr": "La corrélation agit en sens opposé sur l'Equity (short corrélation : moins chère quand ρ monte) et le Senior (long corrélation : explose en crise systémique).",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
