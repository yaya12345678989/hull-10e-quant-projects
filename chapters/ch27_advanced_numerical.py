"""Chapitre 27 — Modèles avancés : Heston (Volatilité Stochastique), Sauts de Merton & Longstaff-Schwartz (LSM)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, bsm_price, implied_vol, crr_binomial, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    vix = float(load_fred("VIX").iloc[-1]) / 100.0
    r = float(load_fred("DGS1").iloc[-1]) / 100.0
    date_str = str(load_fred("VIX").index[-1])[:10]

    S0, T = 100.0, 0.5
    rng = np.random.default_rng(27)
    n_paths, n_steps = 16000, 100
    dt = T / n_steps

    # 1. Heston Stochastic Volatility MC (kappa=2.5, theta=vix^2, xi=0.45, rho=-0.70)
    kappa, theta, xi, rho = 2.5, vix ** 2, 0.45, -0.70
    S_h = np.full(n_paths, S0)
    v_h = np.full(n_paths, vix ** 2)
    for _ in range(n_steps):
        z1 = rng.standard_normal(n_paths)
        z2 = rho * z1 + np.sqrt(1 - rho * rho) * rng.standard_normal(n_paths)
        vp = np.maximum(v_h, 0.0)
        S_h *= np.exp((r - 0.5 * vp) * dt + np.sqrt(vp * dt) * z1)
        v_h = np.maximum(v_h + kappa * (theta - vp) * dt + xi * np.sqrt(vp * dt) * z2, 1e-6)

    # 2. Merton Jump-Diffusion (lambda=0.8 jumps/yr, mu_J=-0.12, sig_J=0.14)
    lam_j, mu_j, sig_j = 0.8, -0.12, 0.14
    k_j = np.exp(mu_j + 0.5 * sig_j ** 2) - 1.0
    sig_diff = np.sqrt(max(vix ** 2 - lam_j * (mu_j ** 2 + sig_j ** 2), 0.01))
    n_jumps = rng.poisson(lam_j * T, n_paths)
    jump_sum = np.array([rng.normal(mu_j, sig_j, nj).sum() if nj > 0 else 0.0 for nj in n_jumps])
    S_j = S0 * np.exp((r - lam_j * k_j - 0.5 * sig_diff ** 2) * T + sig_diff * np.sqrt(T) * rng.standard_normal(n_paths) + jump_sum)

    strikes = np.linspace(80, 120, 17)
    disc = np.exp(-r * T)
    iv_heston, iv_jump = [], []
    for K in strikes:
        c_h = float(disc * np.mean(np.maximum(S_h - K, 0.0)))
        c_j = float(disc * np.mean(np.maximum(S_j - K, 0.0)))
        iv_heston.append(implied_vol(c_h, S0, K, T, r, 0.0, "call") * 100.0)
        iv_jump.append(implied_vol(c_j, S0, K, T, r, 0.0, "call") * 100.0)

    # 3. Longstaff-Schwartz (LSM) Monte Carlo for 1Y American Put (K=100) vs CRR(250)
    T_lsm, steps_lsm, n_lsm = 1.0, 50, 12000
    dt_l = T_lsm / steps_lsm
    Z = rng.standard_normal((n_lsm // 2, steps_lsm))
    Z = np.vstack([Z, -Z])
    paths_l = S0 * np.exp(np.cumsum((r - 0.5 * vix * vix) * dt_l + vix * np.sqrt(dt_l) * Z, axis=1))
    cf = np.maximum(100.0 - paths_l[:, -1], 0.0)
    for t in range(steps_lsm - 2, -1, -1):
        cf *= np.exp(-r * dt_l)
        S_t = paths_l[:, t]
        itm = S_t < 100.0
        if np.sum(itm) > 10:
            X = S_t[itm] / 100.0
            A = np.column_stack([np.ones_like(X), X, X ** 2, X ** 3])
            coef, *_ = np.linalg.lstsq(A, cf[itm], rcond=None)
            cont_est = A @ coef
            ex_now = 100.0 - S_t[itm]
            do_ex = ex_now > cont_est
            idx_itm = np.where(itm)[0]
            cf[idx_itm[do_ex]] = ex_now[do_ex]
    p_lsm = float(np.mean(cf * np.exp(-r * dt_l)))
    p_crr_ref = crr_binomial(S0, 100.0, 1.0, r, vix, N=250, q=0.0, opt="put", american=True)

    fig, ax = new_figure()
    ax.plot(strikes, iv_heston, "o-", color=GOLD, lw=2.2, label="Heston Vol Stochastique (ρ=-0,70)")
    ax.plot(strikes, iv_jump, "s--", color=BLUE, lw=1.8, label="Merton Jump-Diffusion (λ=0,8, μ_J=-12%)")
    ax.axhline(vix * 100, color=GREEN, ls=":", lw=1.2, label=f"BSM plat ({vix*100:.1f}%)")
    ax.set_title(f"Ch. 27 — Skew Heston vs Sauts de Merton (6M) · LSM Put US = {p_lsm:.2f}$ (CRR {p_crr_ref:.2f}$)")
    ax.set_xlabel("Strike K (% du spot)")
    ax.set_ylabel("Vol implicite (%)")
    ax.legend(frameon=False, labelcolor=INK, fontsize=8.2)
    chart = save_chart(fig, 27)

    return {
        "chapter": 27,
        "title_fr": "Modèles Avancés : Heston, Sauts de Merton & Monte Carlo Américain (LSM)",
        "title_en": "Advanced Models: Heston Stochastic Vol, Merton Jumps & Longstaff-Schwartz MC",
        "data_date": date_str,
        "source": "FRED (VIXCLS, DGS1)",
        "metrics": {
            "Skew Heston (85% vs 115%)": f"{iv_heston[2]:.1f}% vs {iv_heston[-3]:.1f}%",
            "Skew Merton Jumps (85% vs 115%)": f"{iv_jump[2]:.1f}% vs {iv_jump[-3]:.1f}%",
            "Put Américain 1Y (LSM vs CRR)": f"${p_lsm:.3f} vs ${p_crr_ref:.3f} (écart {abs(p_lsm-p_crr_ref):.3f}$)",
        },
        "takeaway_fr": "Les sauts creusent un skew court terme marqué tandis que Heston génère un skew persistant ; Longstaff-Schwartz étend l'exercice américain aux payoffs multi-facteurs.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
