"""Chapitre 09 — Risque de crédit contrepartie & XVA : EE, PFE 95%, CVA, DVA et FVA sur un IRS 5Y (FRED)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_treasury_curve, load_fred, bootstrap_zero_curve, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    date_str, mats, par_y = load_treasury_curve()
    z_t, z_r, _ = bootstrap_zero_curve(mats, par_y)
    bbb_oas = float(load_fred("BBB_OAS").iloc[-1]) / 100.0  # Corporate counterparty spread
    aa_oas = float(load_fred("AA_OAS").iloc[-1]) / 100.0    # Bank own funding/credit spread

    # Simulate 3,000 Hull-White 1F short-rate paths over 5Y for a $100M 5Y par swap
    rng = np.random.default_rng(7)
    notional = 100_000_000.0
    T = 5.0
    steps = 20  # quarterly
    dt = T / steps
    t_grid = np.linspace(0, T, steps + 1)
    n_paths = 3000

    a = 0.08
    sigma_r = 0.0115
    r0 = float(np.interp(0.25, z_t, z_r))
    r_bar = float(np.interp(5.0, z_t, z_r))

    rates = np.zeros((n_paths, steps + 1))
    rates[:, 0] = r0
    for k in range(steps):
        dW = rng.standard_normal(n_paths) * np.sqrt(dt)
        rates[:, k + 1] = rates[:, k] + a * (r_bar - rates[:, k]) * dt + sigma_r * dW

    # Approximate mark-to-market of a 5Y receive-fixed par swap at each quarterly step
    pay_t = np.arange(0.5, 5.5, 0.5)
    dfs0 = np.exp(-np.interp(pay_t, z_t, z_r) * pay_t)
    par_k = (1.0 - dfs0[-1]) / (0.5 * np.sum(dfs0))

    mtm = np.zeros((n_paths, steps + 1))
    for k in range(1, steps):
        tau = T - t_grid[k]
        # Remaining duration approximation of swap sensitivity to rate shift
        rem_ann = (1.0 - np.exp(-r_bar * tau)) / r_bar
        # Par rate shifts ~ proportionally to short rate shift damped by mean reversion
        d_swap = (rates[:, k] - r0) * (1.0 - np.exp(-a * tau)) / (a * tau)
        mtm[:, k] = -notional * d_swap * rem_ann

    pos_exp = np.maximum(mtm, 0.0)
    neg_exp = np.maximum(-mtm, 0.0)
    ee = pos_exp.mean(axis=0)
    ene = neg_exp.mean(axis=0)
    pfe95 = np.percentile(pos_exp, 95, axis=0)

    # Unilateral CVA, DVA, and FVA (LGD = 60%, hazard lambda = s / LGD)
    lgd = 0.60
    lam_c = bbb_oas / lgd
    lam_b = aa_oas / lgd
    dfs_grid = np.exp(-np.interp(t_grid, z_t, z_r) * t_grid)
    cva = 0.0
    dva = 0.0
    fva = 0.0
    for k in range(1, steps + 1):
        dp_c = np.exp(-lam_c * t_grid[k - 1]) - np.exp(-lam_c * t_grid[k])
        dp_b = np.exp(-lam_b * t_grid[k - 1]) - np.exp(-lam_b * t_grid[k])
        ee_mid = 0.5 * (ee[k - 1] + ee[k])
        ene_mid = 0.5 * (ene[k - 1] + ene[k])
        cva += lgd * dfs_grid[k] * ee_mid * dp_c
        dva += lgd * dfs_grid[k] * ene_mid * dp_b
        # FVA: funding spread ~ aa_oas applied to net uncollateralized exposure
        fva += dfs_grid[k] * (ee_mid - ene_mid) * aa_oas * dt

    cva_bps = (cva / (notional * (0.5 * np.sum(dfs0)))) * 1e4

    fig, ax = new_figure()
    ax.plot(t_grid, pfe95 / 1e6, color=CORAL, ls="--", lw=1.8, label=f"PFE 95% (pic {pfe95.max()/1e6:.2f} M$)")
    ax.plot(t_grid, ee / 1e6, color=GOLD, lw=2.3, label=f"EE (Expected Exposure, pic {ee.max()/1e6:.2f} M$)")
    ax.fill_between(t_grid, 0, ee / 1e6, color=GOLD, alpha=0.14)
    ax.plot(t_grid, -ene / 1e6, color=BLUE, lw=1.6, label="ENE (Exposition banque / DVA)")
    ax.axhline(0, color=INK, lw=0.6, alpha=0.4)
    ax.set_title("Ch. 09 — Profil d'Exposition (Hump) & XVA d'un IRS 5Y 100 M$ (BBB vs AA)")
    ax.set_xlabel("Temps (années)")
    ax.set_ylabel("Exposition (M$)")
    ax.legend(frameon=False, labelcolor=INK, fontsize=8.2)
    chart = save_chart(fig, 9)

    return {
        "chapter": 9,
        "title_fr": "Crédit & Coûts de Financement (XVA) : EE, PFE 95%, CVA, DVA & FVA sur IRS 5Y",
        "title_en": "Counterparty Credit & XVA: EE, PFE 95%, CVA, DVA & FVA on 5Y IRS",
        "data_date": date_str,
        "source": "US Treasury Curve + FRED (ICE BofA BBB & AA OAS)",
        "metrics": {
            "Spread Contrepartie BBB / Banque AA": f"{bbb_oas*1e4:.0f} pb / {aa_oas*1e4:.0f} pb",
            "Pic EE / PFE 95%": f"{ee.max()/1e6:.2f} M$ / {pfe95.max()/1e6:.2f} M$",
            "CVA (coût crédit client)": f"{cva/1e3:.1f} k$ ({cva_bps:.2f} pb/an)",
            "DVA (crédit propre banque)": f"{dva/1e3:.1f} k$",
            "FVA (coût financement)": f"{fva/1e3:+.1f} k$",
        },
        "takeaway_fr": "La bosse d'exposition (diffusion vs amortissement) explique pourquoi un sales taux doit intégrer le CVA (~2 pb/an pour un client BBB non collatéralisé) dans son prix client.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
