"""Chapitre 13 — Arbres binomiaux CRR : convergence vers BSM & frontière d'exercice américain."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, bsm_price, crr_binomial, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    ndx = load_fred("NASDAQ")
    vxn = load_fred("VXN")
    r = float(load_fred("DGS1").iloc[-1]) / 100.0
    S0 = float(ndx.iloc[-1])
    sig = float(vxn.iloc[-1]) / 100.0
    date_str = str(ndx.index[-1])[:10]
    K, T = S0, 1.0

    bsm_eur = bsm_price(S0, K, T, r, sig, 0.0, "put")
    steps_list = [10, 15, 20, 30, 40, 60, 80, 100, 150, 200, 300]
    eur_vals = [crr_binomial(S0, K, T, r, sig, N=n, q=0.0, opt="put", american=False) for n in steps_list]
    amr_vals = [crr_binomial(S0, K, T, r, sig, N=n, q=0.0, opt="put", american=True) for n in steps_list]

    # Compute critical early exercise boundary S*(t) on a 120-step tree
    N = 120
    dt = T / N
    u = np.exp(sig * np.sqrt(dt))
    d = 1.0 / u
    p = (np.exp(r * dt) - d) / (u - d)
    disc = np.exp(-r * dt)
    j = np.arange(N + 1)
    V = np.maximum(K - S0 * (u ** j) * (d ** (N - j)), 0.0)
    boundary_t, boundary_s = [], []
    for i in range(N - 1, 0, -1):
        V_cont = disc * (p * V[1:] + (1.0 - p) * V[:-1])
        jj = np.arange(i + 1)
        Si = S0 * (u ** jj) * (d ** (i - jj))
        ex = np.maximum(K - Si, 0.0)
        ex_mask = ex > V_cont + 1e-8
        if np.any(ex_mask):
            boundary_t.append(i * dt)
            boundary_s.append(float(Si[ex_mask].max()))
        V = np.maximum(V_cont, ex)

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(steps_list, eur_vals, "o-", color=BLUE, ms=4, lw=1.6, label="CRR Européen")
    ax1.axhline(bsm_eur, color=GREEN, ls="--", lw=1.4, label=f"BSM exact ({bsm_eur:.1f})")
    ax1.plot(steps_list, amr_vals, "s-", color=GOLD, ms=4, lw=1.8, label=f"CRR Américain ({amr_vals[-1]:.1f})")
    ax1.set_title("Convergence CRR (Put NASDAQ ATM 1Y)")
    ax1.set_xlabel("Nombre de pas N")
    ax1.set_ylabel("Prix (points)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    ax2.plot(boundary_t[::-1], np.array(boundary_s[::-1]) / K * 100, color=CORAL, lw=2.0, label="Frontière d'exercice S*(t) / K")
    ax2.axhline(100, color=INK, ls=":", lw=0.8, alpha=0.5)
    ax2.set_title("Frontière Optimale d'Exercice Anticipé")
    ax2.set_xlabel("Temps t (années)")
    ax2.set_ylabel("Seuil critique S*(t) (% Strike)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=8)
    chart = save_chart(fig, 13)

    return {
        "chapter": 13,
        "title_fr": "Arbres Binomiaux CRR : Convergence BSM & Frontière d'Exercice Américain",
        "title_en": "Binomial Trees: CRR Convergence to BSM & American Put Exercise Frontier",
        "data_date": date_str,
        "source": "FRED (NASDAQCOM, VXNCLS, DGS1)",
        "metrics": {
            "NASDAQ / VXN": f"{S0:.0f} / {sig*100:.2f}%",
            "BSM vs CRR(300) Européen": f"{bsm_eur:.2f} vs {eur_vals[-1]:.2f} (écart {abs(bsm_eur-eur_vals[-1]):.2f})",
            "Put Américain CRR(300)": f"{amr_vals[-1]:.2f} (+{(amr_vals[-1]-bsm_eur):.2f} pts)",
            "Seuil exercice à t=0.5a": f"{boundary_s[len(boundary_s)//2]/K*100:.1f}% du strike",
        },
        "takeaway_fr": "L'arbre CRR converge en O(1/N) vers BSM avec oscillations pair/impair et capture exactement la frontière optimale d'exercice anticipé.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
