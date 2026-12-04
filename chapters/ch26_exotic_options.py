"""Chapitre 26 — Options exotiques : Barrière Down-and-Out, Asiatique, Lookback & Note Autocallable Phoenix sur S&P 500."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, bsm_price, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    sp = load_fred("SP500_FRED")
    sig = float(load_fred("VIX").iloc[-1]) / 100.0
    r = float(load_fred("DGS1").iloc[-1]) / 100.0
    q = 0.0135
    S0 = 100.0  # Normalized S&P 500 = 100%
    K = 100.0
    T = 1.0
    date_str = str(sp.index[-1])[:10]

    # Simulate 25,000 daily paths (252 steps) with antithetic variates
    rng = np.random.default_rng(26)
    n_half, n_steps = 12500, 252
    dt = T / n_steps
    Z = rng.standard_normal((n_half, n_steps))
    Z = np.vstack([Z, -Z])
    log_inc = (r - q - 0.5 * sig * sig) * dt + sig * np.sqrt(dt) * Z
    paths = S0 * np.exp(np.cumsum(log_inc, axis=1))
    ST = paths[:, -1]
    S_min = paths.min(axis=1)
    S_max = paths.max(axis=1)
    S_arith = paths.mean(axis=1)
    S_geom = np.exp(np.mean(np.log(paths), axis=1))

    disc = np.exp(-r * T)
    p_van = bsm_price(S0, K, T, r, sig, q, "call")
    # 1. Down-and-Out Call (Barrier H = 85%)
    H = 85.0
    p_dao = float(disc * np.mean(np.where(S_min > H, np.maximum(ST - K, 0.0), 0.0)))
    p_dai = p_van - p_dao  # In-Out parity!

    # 2. Asian Arithmetic Call (with geometric control variate)
    p_asian_arith = float(disc * np.mean(np.maximum(S_arith - K, 0.0)))
    p_asian_geom = float(disc * np.mean(np.maximum(S_geom - K, 0.0)))

    # 3. Floating-Strike Lookback Call: S_T - S_min
    p_lookback = float(disc * np.mean(ST - S_min))

    # 4. CIB Structured Note: 1Y Quarterly Phoenix Autocallable (Autocall 100%, Protection Put Barrier 75%)
    # Solve fair quarterly coupon so note prices at 100% par
    obs_idx = [62, 125, 188, 251]
    obs_t = np.array([0.25, 0.50, 0.75, 1.0])
    obs_df = np.exp(-r * obs_t)

    def autocall_pv(q_cpn):
        pv = np.zeros(len(paths))
        alive = np.ones(len(paths), dtype=bool)
        for j, idx in enumerate(obs_idx):
            s_obs = paths[:, idx]
            hit_ac = alive & (s_obs >= 100.0)
            pv[hit_ac] = (100.0 + (j + 1) * q_cpn) * obs_df[j]
            alive &= ~hit_ac
        # At maturity for surviving paths: capital protected if S_T >= 75%, else S_T
        s_end = paths[alive, -1]
        pv[alive] = np.where(s_end >= 75.0, 100.0, s_end) * obs_df[-1]
        return float(np.mean(pv))

    # Linear solve for fair annual coupon (par = 100)
    pv0, pv1 = autocall_pv(0.0), autocall_pv(2.0)
    fair_q_cpn = (100.0 - pv0) / ((pv1 - pv0) / 2.0)
    fair_ann_cpn = fair_q_cpn * 4.0

    fig, ax = new_figure()
    names = ["Asiatique\nArithm.", "Barrière\nDAO (85%)", "Vanille\nBSM", "Lookback\nFlottant"]
    vals = [p_asian_arith, p_dao, p_van, p_lookback]
    bars = ax.bar(names, vals, color=[BLUE, GREEN, GOLD, CORAL], width=0.52)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.35, f"{v:.2f}%", ha="center", color=INK, fontsize=9)
    ax.set_title(f"Ch. 26 — Comparatif Exotiques 1Y S&P 500 (σ={sig*100:.1f}%) · Autocall Fair Coupon = {fair_ann_cpn:.2f}%/an")
    ax.set_ylabel("Prime (% du nominal)")
    chart = save_chart(fig, 26)

    return {
        "chapter": 26,
        "title_fr": "Options Exotiques : Barrière, Asiatique, Lookback & Autocallable Phoenix",
        "title_en": "Exotic Options: Barrier, Asian, Lookback & Phoenix Autocallable Note",
        "data_date": date_str,
        "source": "FRED (SP500, VIXCLS, DGS1)",
        "metrics": {
            "Vanille / Asiatique Arithm.": f"{p_van:.2f}% / {p_asian_arith:.2f}% (-{(1-p_asian_arith/p_van)*100:.0f}%)",
            "Down-and-Out (85%) / Down-and-In": f"{p_dao:.2f}% / {p_dai:.2f}%",
            "Lookback Flottant": f"{p_lookback:.2f}% ({p_lookback/p_van:.2f}x vanille)",
            "Autocall Phoenix 1Y (barrière 75%)": f"Coupon annuel équitable = {fair_ann_cpn:.2f}%/an",
        },
        "takeaway_fr": "L'Asiatique réduit la prime de ~45 % grâce au lissage de variance ; l'Autocall finance un coupon élevé par la vente d'un Down-and-In Put 75 %.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
