"""Chapitre 16 — Stock-Options Salariés (ESO) : Modèle Hull-White avec vesting, turnover, seuil M & dilution."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, bsm_price, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def eso_hull_white_tree(S0, K, T, r, sigma, vesting_y=3.0, exit_rate=0.05, M=2.2, N=200):
    dt = T / N
    u = np.exp(sigma * np.sqrt(dt))
    d = 1.0 / u
    p = (np.exp(r * dt) - d) / (u - d)
    disc = np.exp(-r * dt)
    j = np.arange(N + 1)
    ST = S0 * (u ** j) * (d ** (N - j))
    V = np.maximum(ST - K, 0.0)
    for i in range(N - 1, -1, -1):
        t = i * dt
        jj = np.arange(i + 1)
        Si = S0 * (u ** jj) * (d ** (i - jj))
        cont = disc * (p * V[1:] + (1.0 - p) * V[:-1])
        intr = np.maximum(Si - K, 0.0)
        if t < vesting_y:
            # Employee exit before vesting -> forfeiture (value 0)
            V = (1.0 - exit_rate * dt) * cont
        else:
            # After vesting: exit forces immediate exercise; if Si >= M*K suboptimal early exercise
            val_if_stay = np.where(Si >= M * K, intr, cont)
            V = (1.0 - exit_rate * dt) * val_if_stay + (exit_rate * dt) * intr
    return float(V[0])


def run():
    r10 = float(load_fred("DGS10").iloc[-1]) / 100.0
    sig = float(load_fred("VXN").iloc[-1]) / 100.0  # Tech stock vol proxy
    date_str = str(load_fred("DGS10").index[-1])[:10]

    S0, K, T = 100.0, 100.0, 10.0  # 10Y grant at-the-money
    bsm_10y = bsm_price(S0, K, T, r10, sig, 0.0, "call")
    multiples = np.linspace(1.3, 3.5, 16)
    eso_vals = [eso_hull_white_tree(S0, K, T, r10, sig, vesting_y=3.0, exit_rate=0.06, M=m) for m in multiples]
    eso_base = eso_hull_white_tree(S0, K, T, r10, sig, vesting_y=3.0, exit_rate=0.06, M=2.0)

    # Dilution adjustment: 10M shares + 1M ESOs -> factor N / (N + M)
    diluted_eso = eso_base * (10.0 / 11.0)

    fig, ax = new_figure()
    ax.plot(multiples, eso_vals, "o-", color=GOLD, lw=2.2, label="Juste valeur ESO (Hull-White, vesting 3a, exit 6%/an)")
    ax.axhline(bsm_10y, color=CORAL, ls="--", lw=1.6, label=f"Call BSM 10Y standard ({bsm_10y:.1f}$)")
    ax.axvline(2.0, color=BLUE, ls=":", lw=1.2, label=f"Seuil typique M=2,0 ({eso_base:.1f}$)")
    ax.set_title("Ch. 16 — Valorisation Stock-Options (IFRS 2 / FAS 123R) vs BSM 10 ans")
    ax.set_xlabel("Multiple d'exercice sous-optimal M = S / K")
    ax.set_ylabel("Juste valeur par option ($)")
    ax.legend(frameon=False, labelcolor=INK, fontsize=8.2)
    chart = save_chart(fig, 16)

    return {
        "chapter": 16,
        "title_fr": "Stock-Options Salariés (ESO) : Arbre Hull-White (Vesting, Turnover & Dilution)",
        "title_en": "Employee Stock Options: Hull-White Tree (Vesting, Early Exercise & Dilution)",
        "data_date": date_str,
        "source": "FRED (DGS10, VXNCLS)",
        "metrics": {
            "Taux 10Y / Vol Tech (VXN)": f"{r10*100:.2f}% / {sig*100:.1f}%",
            "BSM 10Y naïf": f"${bsm_10y:.2f}",
            "ESO Hull-White (M=2,0 · exit 6%)": f"${eso_base:.2f} (-{(1-eso_base/bsm_10y)*100:.1f}% vs BSM)",
            "Valeur ajustée dilution (10%)": f"${diluted_eso:.2f}",
        },
        "takeaway_fr": "La non-transférabilité, la période d'acquisition (vesting) et l'exercice anticipé sous-optimal réduisent fortement le coût comptable IFRS 2 par rapport à un BSM 10 ans.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
