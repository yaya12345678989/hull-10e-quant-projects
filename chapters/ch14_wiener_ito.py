"""Chapitre 14 — Processus de Wiener & Lemme d'Itô : test empirique du GBM sur S&P 500 (2020–2026)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from scipy.stats import norm, skew, kurtosis
from quant_core import load_fred, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    sp = load_fred("SP500_FRED")
    log_ret = np.log(sp / sp.shift(1)).dropna()
    mu_daily = float(log_ret.mean())
    sig_daily = float(log_ret.std(ddof=1))
    sig_ann = sig_daily * np.sqrt(252)
    # Itô's lemma: E[ln(S_T/S_0)] = (mu - 0.5*sigma^2)*T => mu = mu_log + 0.5*sigma^2
    mu_log_ann = mu_daily * 252
    mu_arith_ann = mu_log_ann + 0.5 * sig_ann ** 2

    sk = float(skew(log_ret))
    ex_kurt = float(kurtosis(log_ret))  # excess kurtosis (0 for normal)

    # Monte Carlo verification of Itô's lemma: E[ln S_T] vs ln(E[S_T]) - 0.5*sigma^2*T
    rng = np.random.default_rng(14)
    S0 = float(sp.iloc[-1])
    T = 1.0
    Z = rng.standard_normal(50000)
    ST = S0 * np.exp((mu_arith_ann - 0.5 * sig_ann ** 2) * T + sig_ann * np.sqrt(T) * Z)
    ito_gap_emp = float(np.log(ST.mean() / S0) - np.mean(np.log(ST / S0)))
    ito_gap_th = 0.5 * sig_ann ** 2 * T

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    xs = np.linspace(-0.06, 0.06, 200)
    ax1.hist(log_ret, bins=75, density=True, color=BLUE, alpha=0.55, label="Log-rendements S&P 500")
    ax1.plot(xs, norm.pdf(xs, mu_daily, sig_daily), color=GOLD, lw=2.0, label="Loi Normale (GBM)")
    ax1.set_xlim(-0.06, 0.06)
    ax1.set_title(f"Distribution S&P 500 (Kurtosis excès = {ex_kurt:.1f})")
    ax1.set_xlabel("Log-rendement journalier")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    # Sample simulated GBM paths from S0
    t_ax = np.linspace(0, 1, 252)
    for k in range(25):
        dW = rng.standard_normal(251) / np.sqrt(252)
        path = S0 * np.exp(np.insert(np.cumsum((mu_arith_ann - 0.5 * sig_ann ** 2) / 252 + sig_ann * dW), 0, 0))
        ax2.plot(t_ax, path, color=GOLD if k == 0 else BLUE, alpha=0.85 if k == 0 else 0.18, lw=1.4 if k == 0 else 0.9)
    ax2.plot(t_ax, S0 * np.exp(mu_arith_ann * t_ax), color=GREEN, lw=2.0, ls="--", label="E[S_t] = S0·exp(μt)")
    ax2.plot(t_ax, S0 * np.exp(mu_log_ann * t_ax), color=CORAL, lw=2.0, ls=":", label="Médiane S0·exp((μ-σ²/2)t)")
    ax2.set_title("Trajectoires GBM & Correction d'Itô (-½σ²t)")
    ax2.set_xlabel("Horizon (années)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=7.8)
    chart = save_chart(fig, 14)

    return {
        "chapter": 14,
        "title_fr": "Wiener & Lemme d'Itô : Validation GBM, Queues Épaisses & Drag de Volatilité (S&P 500)",
        "title_en": "Wiener Processes & Itô's Lemma: Empirical GBM & Volatility Drag on S&P 500",
        "data_date": str(sp.index[-1])[:10],
        "source": f"FRED (SP500, {len(log_ret)} séances réelles)",
        "metrics": {
            "μ arithmétique / μ composé": f"{mu_arith_ann*100:.2f}% / {mu_log_ann*100:.2f}%",
            "Volatilité annualisée σ": f"{sig_ann*100:.2f}%",
            "Skewness / Excess Kurtosis": f"{sk:.2f} / {ex_kurt:.2f} (queues épaisses)",
            "Correction d'Itô (½σ²T)": f"Théorique {ito_gap_th*100:.3f}% vs MC {ito_gap_emp*100:.3f}%",
        },
        "takeaway_fr": "Le lemme d'Itô crée un écart exact de ½σ² entre rendement moyen et rendement composé ; en réalité, le kurtosis élevé du S&P 500 motive les modèles à sauts/vol stochastique.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
