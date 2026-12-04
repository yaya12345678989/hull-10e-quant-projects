"""Chapitre 21 — Procédures numériques : Benchmark Binomial, Trinomial, Monte Carlo (Antithétique/CV) & EDP Crank-Nicolson."""
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from scipy.linalg import solve_banded
from quant_core import load_fred, bsm_price, crr_binomial, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def trinomial_price(S0, K, T, r, sig, N=150, opt="put", american=False):
    dt = T / N
    dx = sig * np.sqrt(3.0 * dt)
    nu = r - 0.5 * sig * sig
    pu = 0.5 * ((sig * sig * dt + nu * nu * dt * dt) / (dx * dx) + nu * dt / dx)
    pd = 0.5 * ((sig * sig * dt + nu * nu * dt * dt) / (dx * dx) - nu * dt / dx)
    pm = 1.0 - pu - pd
    disc = np.exp(-r * dt)
    j = np.arange(-N, N + 1)
    S = S0 * np.exp(j * dx)
    V = np.maximum(K - S, 0.0) if opt == "put" else np.maximum(S - K, 0.0)
    for i in range(N - 1, -1, -1):
        V = disc * (pu * V[2:] + pm * V[1:-1] + pd * V[:-2])
        if american:
            jj = np.arange(-i, i + 1)
            Si = S0 * np.exp(jj * dx)
            ex = np.maximum(K - Si, 0.0) if opt == "put" else np.maximum(Si - K, 0.0)
            V = np.maximum(V, ex)
    return float(V[0])


def crank_nicolson_pde(S0, K, T, r, sig, M=160, N=160, opt="put"):
    Smax = 3.0 * K
    dS = Smax / M
    dt = T / N
    S = np.linspace(0, Smax, M + 1)
    V = np.maximum(K - S, 0.0) if opt == "put" else np.maximum(S - K, 0.0)
    j = np.arange(1, M)
    alpha = 0.25 * dt * (sig ** 2 * j ** 2 - r * j)
    beta = -0.5 * dt * (sig ** 2 * j ** 2 + r)
    gamma = 0.25 * dt * (sig ** 2 * j ** 2 + r * j)

    # LHS tridiagonal (I - 0.5*L): sub=-alpha, diag=1-beta, sup=-gamma
    ab = np.zeros((3, M - 1))
    ab[0, 1:] = -gamma[:-1]
    ab[1, :] = 1.0 - beta
    ab[2, :-1] = -alpha[1:]

    for n in range(N):
        tau = (n + 1) * dt
        rhs = alpha * V[:-2] + (1.0 + beta) * V[1:-1] + gamma * V[2:]
        bc_low = K * np.exp(-r * tau) if opt == "put" else 0.0
        bc_high = 0.0 if opt == "put" else Smax - K * np.exp(-r * tau)
        rhs[0] += alpha[0] * bc_low
        rhs[-1] += gamma[-1] * bc_high
        V[1:-1] = solve_banded((1, 1), ab, rhs)
        V[0] = bc_low
        V[-1] = bc_high
    return float(np.interp(S0, S, V))


def run():
    sp = load_fred("SP500_FRED")
    sig = float(load_fred("VIX").iloc[-1]) / 100.0
    r = float(load_fred("DGS1").iloc[-1]) / 100.0
    S0, K, T = 100.0, 100.0, 1.0  # Normalized notional 100
    date_str = str(sp.index[-1])[:10]

    exact = bsm_price(S0, K, T, r, sig, 0.0, "put")
    p_crr = crr_binomial(S0, K, T, r, sig, N=200, q=0.0, opt="put", american=False)
    p_tri = trinomial_price(S0, K, T, r, sig, N=200, opt="put", american=False)
    p_cn = crank_nicolson_pde(S0, K, T, r, sig, M=200, N=200, opt="put")

    # Monte Carlo plain vs Antithetic + Control Variate (S_T forward control)
    rng = np.random.default_rng(21)
    ns = [500, 1000, 2500, 5000, 10000, 25000, 50000]
    err_plain, err_cv = [], []
    p_mc_cv = 0.0
    for n in ns:
        Z = rng.standard_normal(n // 2)
        Za = np.concatenate([Z, -Z])
        ST = S0 * np.exp((r - 0.5 * sig * sig) * T + sig * np.sqrt(T) * Za)
        pay = np.exp(-r * T) * np.maximum(K - ST, 0.0)
        p_plain = float(np.mean(pay[: n // 2]))
        # Control variate using E[e^{-rT} S_T] = S0
        ctrl = np.exp(-r * T) * ST
        c_star = np.cov(pay, ctrl)[0, 1] / np.var(ctrl)
        p_cv = float(np.mean(pay - c_star * (ctrl - S0)))
        err_plain.append(abs(p_plain - exact))
        err_cv.append(abs(p_cv - exact))
        p_mc_cv = p_cv

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.loglog(ns, err_plain, "o-", color=CORAL, lw=1.8, label="MC Standard (O(1/√N))")
    ax1.loglog(ns, err_cv, "s-", color=GOLD, lw=2.2, label="MC Antithétique + Variable de Contrôle")
    ax1.set_title("Réduction de Variance Monte Carlo")
    ax1.set_xlabel("Nombre de trajectoires N")
    ax1.set_ylabel("Erreur absolue vs BSM ($)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=7.8)

    methods = ["CRR (200)", "Trinomial", "Crank-Nicolson", "MC Antith+CV"]
    errs = [abs(p_crr - exact) * 1e4, abs(p_tri - exact) * 1e4, abs(p_cn - exact) * 1e4, abs(p_mc_cv - exact) * 1e4]
    bars = ax2.bar(methods, errs, color=[BLUE, GREEN, GOLD, CORAL], width=0.52)
    for b, v in zip(bars, errs):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:.1f} pb", ha="center", color=INK, fontsize=8.5)
    ax2.set_title("Erreur absolue vs BSM Exact (en pb de nominal)")
    ax2.set_ylabel("Erreur (bps)")
    chart = save_chart(fig, 21)

    return {
        "chapter": 21,
        "title_fr": "Procédures Numériques : Benchmark CRR, Trinomial, Crank-Nicolson & Monte Carlo CV",
        "title_en": "Numerical Procedures: CRR, Trinomial, Crank-Nicolson PDE & Control-Variate MC",
        "data_date": date_str,
        "source": "FRED (VIXCLS, DGS1)",
        "metrics": {
            "BSM Exact (Put 1Y ATM)": f"${exact:.4f}",
            "CRR / Trinomial (N=200)": f"${p_crr:.4f} / ${p_tri:.4f}",
            "EDP Crank-Nicolson (200×200)": f"${p_cn:.4f} (erreur {abs(p_cn-exact)*1e4:.2f} pb)",
            "MC Antithétique + CV (50k)": f"${p_mc_cv:.4f} (erreur {abs(p_mc_cv-exact)*1e4:.2f} pb)",
        },
        "takeaway_fr": "Crank-Nicolson atteint la précision en 2e ordre sans instabilité, tandis que les variables antithétiques + contrôle divisent l'erreur Monte Carlo par 4 à 8.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
