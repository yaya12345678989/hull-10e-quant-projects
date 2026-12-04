"""Chapitre 20 — Smile de volatilité : Skew Actions vs Smile FX & Densité Risque-Neutre (Breeden-Litzenberger)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from scipy.stats import lognorm
from quant_core import load_fred, bsm_price, sabr_iv, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    sp = load_fred("SP500_FRED")
    vix = float(load_fred("VIX").iloc[-1]) / 100.0
    r = float(load_fred("DGS6MO").iloc[-1]) / 100.0
    S0 = float(sp.iloc[-1])
    q = 0.0135
    T = 0.5
    F0 = S0 * np.exp((r - q) * T)
    date_str = str(sp.index[-1])[:10]

    # Calibrate SABR equity skew (rho = -0.68, nu = 0.55) vs FX smile (rho = -0.08, nu = 0.65)
    K_grid = np.linspace(F0 * 0.72, F0 * 1.28, 121)
    iv_eq = np.array([sabr_iv(F0, K, T, alpha=vix, beta=1.0, rho=-0.68, nu=0.55) for K in K_grid])
    iv_fx = np.array([sabr_iv(F0, K, T, alpha=vix, beta=1.0, rho=-0.05, nu=0.65) for K in K_grid])

    # Breeden-Litzenberger risk-neutral density f_Q(K) = exp(rT) * d^2C/dK^2
    dK = K_grid[1] - K_grid[0]
    calls_skew = np.array([bsm_price(S0, K, T, r, sig, q, "call") for K, sig in zip(K_grid, iv_eq)])
    calls_flat = np.array([bsm_price(S0, K, T, r, vix, q, "call") for K in K_grid])
    pdf_skew = np.exp(r * T) * np.diff(calls_skew, 2) / (dK ** 2)
    pdf_flat = np.exp(r * T) * np.diff(calls_flat, 2) / (dK ** 2)
    K_mid = K_grid[1:-1]

    # Tail crash probability P_Q(S_T < 0.85 * F0) under skew vs lognormal
    mask_crash = K_mid < 0.85 * F0
    p_crash_skew = float(np.trapz(pdf_skew[mask_crash], K_mid[mask_crash]))
    p_crash_flat = float(np.trapz(pdf_flat[mask_crash], K_mid[mask_crash]))
    skew_90_110 = (np.interp(0.9 * F0, K_grid, iv_eq) - np.interp(1.1 * F0, K_grid, iv_eq)) * 100.0

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(K_grid / F0 * 100, iv_eq * 100, color=GOLD, lw=2.2, label="Skew Actions (S&P 500, ρ=-0,68)")
    ax1.plot(K_grid / F0 * 100, iv_fx * 100, color=BLUE, ls="--", lw=1.8, label="Smile FX symétrique (ρ=-0,05)")
    ax1.axhline(vix * 100, color=GREEN, ls=":", lw=1.2, label=f"BSM plat ({vix*100:.2f}%)")
    ax1.set_title("Smile & Skew Implicites SABR (6M)")
    ax1.set_xlabel("Moneyness K / F0 (%)")
    ax1.set_ylabel("Vol implicite (%)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=7.8)

    ax2.plot(K_mid / F0 * 100, pdf_skew * 1000, color=GOLD, lw=2.2, label="Densité implicite (Skew)")
    ax2.plot(K_mid / F0 * 100, pdf_flat * 1000, color=BLUE, ls="--", lw=1.6, label="Densité log-normale (BSM)")
    ax2.fill_between(K_mid[mask_crash] / F0 * 100, 0, pdf_skew[mask_crash] * 1000, color=CORAL, alpha=0.28, label="Queue gauche (-15%)")
    ax2.set_title("Densité Risque-Neutre (Breeden-Litzenberger)")
    ax2.set_xlabel("S_T / F0 (%)")
    ax2.set_ylabel("Densité ×1000")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=7.8)
    chart = save_chart(fig, 20)

    return {
        "chapter": 20,
        "title_fr": "Smile de Volatilité : Skew SABR & Densité Risque-Neutre (Breeden-Litzenberger)",
        "title_en": "Volatility Smiles: Equity Skew vs FX Smile & Breeden-Litzenberger Density",
        "data_date": date_str,
        "source": "FRED (SP500, VIXCLS, DGS6MO)",
        "metrics": {
            "VIX ATM 6M": f"{vix*100:.2f}%",
            "Skew 90%–110% (S&P 500)": f"+{skew_90_110:.2f} pts de vol",
            "Prob. krach (-15%) BSM plat": f"{p_crash_flat*100:.2f}%",
            "Prob. krach (-15%) Implicite Skew": f"{p_crash_skew*100:.2f}% ({p_crash_skew/max(p_crash_flat,1e-6):.2f}x BSM)",
        },
        "takeaway_fr": "Le skew négatif des actions traduit une queue gauche risque-neutre nettement plus lourde que la loi log-normale (effets levier + crashophobia).",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
