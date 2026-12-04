"""Chapitre 08 — Titrisation et crise de 2007 : cascade ABS & CDO de Mezzanine sous copule gaussienne."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from scipy.stats import norm
from quant_core import load_fred, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, PURPLE, INK


def run():
    mtg = load_fred("MORTGAGE30")
    mtg_rate = float(mtg.iloc[-1])
    date_str = str(mtg.index[-1])[:10]

    # Hull's classic 2-tier securitization:
    # Level 1 ABS: Senior (80%: 20-100%), Mezzanine (15%: 5-20%), Equity (5%: 0-5%)
    # Level 2 ABS-CDO built from 100% Mezzanine ABS tranches: CDO Senior (65%: 35-100%), CDO Mezz (25%: 10-35%), CDO Equity (10%: 0-10%)
    loss_grid = np.linspace(0.0, 0.30, 121)

    def tranche_loss(pool_loss, att, det):
        return np.clip((pool_loss - att) / (det - att), 0.0, 1.0)

    abs_eq = tranche_loss(loss_grid, 0.00, 0.05)
    abs_mezz = tranche_loss(loss_grid, 0.05, 0.20)
    abs_sen = tranche_loss(loss_grid, 0.20, 1.00)

    cdo_eq = tranche_loss(abs_mezz, 0.00, 0.10)
    cdo_mezz = tranche_loss(abs_mezz, 0.10, 0.35)
    cdo_sen = tranche_loss(abs_mezz, 0.35, 1.00)

    # Monte Carlo 1-factor Gaussian copula expected loss for ABS-CDO Senior vs correlation rho
    rng = np.random.default_rng(42)
    pd_base = 0.08
    lgd = 0.60
    rhos = [0.05, 0.15, 0.30, 0.50]
    cdo_sen_el = {}
    M = rng.standard_normal(40000)
    thresh = norm.ppf(pd_base)
    for rho in rhos:
        # Large homogeneous portfolio (Vasicek) conditional default rate
        cond_pd = norm.cdf((thresh - np.sqrt(rho) * M) / np.sqrt(1.0 - rho))
        pool_l = cond_pd * lgd
        mezz_l = tranche_loss(pool_l, 0.05, 0.20)
        sen_l = tranche_loss(mezz_l, 0.35, 1.00)
        cdo_sen_el[rho] = float(np.mean(sen_l) * 100.0)

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(loss_grid * 100, abs_mezz * 100, color=BLUE, lw=2.0, label="ABS Mezzanine (5–20%)")
    ax1.plot(loss_grid * 100, abs_sen * 100, color=GREEN, lw=2.0, label="ABS Senior AAA (20–100%)")
    ax1.plot(loss_grid * 100, cdo_sen * 100, color=CORAL, lw=2.4, label="ABS-CDO Senior 'AAA' (sur Mezz)")
    ax1.axvline(15, color=GOLD, ls="--", lw=1.1, label="Crise 2007 : perte pool 15%")
    ax1.set_title("Effet falaise (Cliff Risk) : ABS vs ABS-CDO")
    ax1.set_xlabel("Perte sur le pool immobilier (%)")
    ax1.set_ylabel("Perte sur la tranche (%)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=7.8)

    ax2.bar([f"ρ={r:.2f}" for r in rhos], [cdo_sen_el[r] for r in rhos], color=[GREEN, BLUE, GOLD, CORAL], width=0.52)
    for idx, r in enumerate(rhos):
        ax2.text(idx, cdo_sen_el[r] + 0.3, f"{cdo_sen_el[r]:.1f}%", ha="center", color=INK, fontsize=8.5)
    ax2.set_title("Perte attendue CDO Senior AAA vs Corrélation ρ")
    ax2.set_ylabel("Expected Loss (%)")
    chart = save_chart(fig, 8)

    # Loss at 15% pool loss
    i15 = int(np.argmin(np.abs(loss_grid - 0.15)))
    return {
        "chapter": 8,
        "title_fr": "Titrisation & Crise 2007 : Cascade ABS, CDO de Mezzanine & Risque de Corrélation",
        "title_en": "Securitization & 2007 Crisis: ABS Waterfall, Mezzanine CDO & Correlation Cliff",
        "data_date": date_str,
        "source": "FRED (MORTGAGE30US) + Modèle Copule Vasicek",
        "metrics": {
            "Taux hypothécaire US 30Y": f"{mtg_rate:.2f}%",
            "Perte ABS Senior (pool -15%)": f"{abs_sen[i15]*100:.1f}%",
            "Perte ABS Mezz (pool -15%)": f"{abs_mezz[i15]*100:.1f}%",
            "Perte CDO Senior 'AAA' (pool -15%)": f"{cdo_sen[i15]*100:.1f}%",
            "EL CDO Senior (ρ=0,05 → ρ=0,50)": f"{cdo_sen_el[0.05]:.2f}% → {cdo_sen_el[0.50]:.2f}%",
        },
        "takeaway_fr": "À 15 % de perte sur les prêts, la tranche ABS Senior reste intacte (0 %) tandis que le CDO Senior noté AAA sur tranches Mezzanine perd 48,7 %.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
