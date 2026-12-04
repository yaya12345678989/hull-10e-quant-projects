"""Chapitre 23 — Estimation des volatilités & corrélations : EWMA (RiskMetrics) vs GARCH(1,1) MLE sur S&P 500."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from quant_core import load_fred, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def fit_garch11(r: np.ndarray):
    var0 = np.var(r)

    def neg_ll(params):
        omega, alpha, beta = params
        if omega <= 1e-10 or alpha <= 0 or beta <= 0 or alpha + beta >= 0.998:
            return 1e12
        n = len(r)
        v = np.empty(n)
        v[0] = var0
        for t in range(1, n):
            v[t] = omega + alpha * (r[t - 1] ** 2) + beta * v[t - 1]
        return float(0.5 * np.sum(np.log(v) + (r ** 2) / v))

    res = minimize(neg_ll, [var0 * 0.05, 0.08, 0.88], method="Nelder-Mead", options={"maxiter": 3000})
    omega, alpha, beta = res.x
    v = np.empty(len(r))
    v[0] = var0
    for t in range(1, len(r)):
        v[t] = omega + alpha * (r[t - 1] ** 2) + beta * v[t - 1]
    return omega, alpha, beta, v


def run():
    sp = load_fred("SP500_FRED")
    wti = load_fred("WTI_SPOT")
    r_sp = np.log(sp / sp.shift(1)).dropna()
    arr = r_sp.values

    # 1. GARCH(1,1) MLE
    omega, alpha, beta, v_garch = fit_garch11(arr)
    vl = omega / (1.0 - alpha - beta)
    vol_lr = float(np.sqrt(vl * 252) * 100.0)
    vol_cur_garch = float(np.sqrt(v_garch[-1] * 252) * 100.0)

    # 2. RiskMetrics EWMA (lambda = 0.94)
    lam = 0.94
    v_ewma = np.empty(len(arr))
    v_ewma[0] = np.var(arr)
    for t in range(1, len(arr)):
        v_ewma[t] = lam * v_ewma[t - 1] + (1.0 - lam) * (arr[t - 1] ** 2)

    # 3. Volatility term structure forecast from GARCH(1,1): E[v_{n+t}] = V_L + (a+b)^t * (v_n - V_L)
    horizons = np.array([5, 21, 63, 126, 252])
    term_vol = []
    ab = alpha + beta
    for H in horizons:
        avg_v = vl + ((1.0 - ab ** H) / (H * (1.0 - ab))) * (v_garch[-1] - vl)
        term_vol.append(float(np.sqrt(avg_v * 252) * 100.0))

    # 4. EWMA dynamic correlation S&P 500 vs WTI
    df2 = pd.concat([sp.rename("sp"), wti.rename("wti")], axis=1).dropna().pct_change().dropna()
    ewm_cov = df2["sp"].ewm(alpha=0.06).cov(df2["wti"])
    ewm_corr = ewm_cov / (df2["sp"].ewm(alpha=0.06).std() * df2["wti"].ewm(alpha=0.06).std())

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(r_sp.index, np.sqrt(v_garch * 252) * 100, color=GOLD, lw=1.4, label=f"GARCH(1,1) MLE (actuel {vol_cur_garch:.1f}%)")
    ax1.plot(r_sp.index, np.sqrt(v_ewma * 252) * 100, color=BLUE, lw=1.1, alpha=0.8, label="EWMA (λ=0,94)")
    ax1.axhline(vol_lr, color=GREEN, ls="--", lw=1.2, label=f"Vol long terme √V_L = {vol_lr:.1f}%")
    ax1.set_title("Volatilité Conditionnelle S&P 500 (2020–2026)")
    ax1.set_ylabel("Vol annualisée (%)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=7.6)

    ax2.plot(ewm_corr.index, ewm_corr, color=CORAL, lw=1.3, label="Corrélation EWMA S&P 500 / WTI")
    ax2.axhline(0, color=INK, lw=0.6, alpha=0.4)
    ax2.set_ylim(-0.6, 0.8)
    ax2.set_title("Corrélation Dynamique EWMA (Actions vs Pétrole)")
    ax2.set_ylabel("Corrélation ρ_t")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=8)
    chart = save_chart(fig, 23)

    return {
        "chapter": 23,
        "title_fr": "Volatilités & Corrélations : Calibration GARCH(1,1) MLE vs EWMA sur S&P 500 & WTI",
        "title_en": "Estimating Volatilities & Correlations: GARCH(1,1) MLE vs EWMA (S&P 500 & WTI)",
        "data_date": str(r_sp.index[-1])[:10],
        "source": f"FRED (SP500 & WTI, {len(arr)} séances)",
        "metrics": {
            "Paramètres GARCH(1,1)": f"α={alpha:.3f}, β={beta:.3f}, α+β={ab:.4f}",
            "Vol long terme √V_L": f"{vol_lr:.2f}%",
            "Prévision GARCH 1M → 1Y": f"{term_vol[1]:.1f}% → {term_vol[-1]:.1f}%",
            "Corrélation EWMA SP500/WTI": f"{float(ewm_corr.iloc[-1]):+.2f} (plage {ewm_corr.min():+.2f} à {ewm_corr.max():+.2f})",
        },
        "takeaway_fr": "Contrairement à l'EWMA, GARCH(1,1) intègre le retour à la moyenne (α+β < 1) et génère une structure par terme réaliste de la volatilité.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
