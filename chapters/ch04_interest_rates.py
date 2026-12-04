"""Chapitre 04 — Marchés de taux : bootstrap courbe zéro-coupon US Treasury, taux forward, duration & convexité."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_treasury_curve, bootstrap_zero_curve, disc_factor, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    date_str, mats, par_y = load_treasury_curve()
    z_t, z_r, z_df = bootstrap_zero_curve(mats, par_y)

    # Instantaneous forward rates f(t) = d(t*z(t))/dt
    fwd_t = z_t[1:]
    fwd_r = (z_t[1:] * z_r[1:] - z_t[:-1] * z_r[:-1]) / (z_t[1:] - z_t[:-1])

    # Price a 10Y semi-annual bond with coupon = 10Y par yield and shock by -200..+200 bps
    y10 = float(np.interp(10.0, mats, par_y))
    cf_t = np.arange(0.5, 10.5, 0.5)
    cfs = np.full_like(cf_t, 100.0 * y10 / 2.0)
    cfs[-1] += 100.0

    def bond_price(dy):
        return float(np.sum(cfs * np.exp(-(y10 + dy) * cf_t)))

    P0 = bond_price(0.0)
    dur = float(np.sum(cf_t * cfs * np.exp(-y10 * cf_t)) / P0)
    conv = float(np.sum((cf_t ** 2) * cfs * np.exp(-y10 * cf_t)) / P0)
    dv01 = P0 * dur * 1e-4

    shocks = np.linspace(-0.02, 0.02, 81)
    exact_p = np.array([bond_price(dy) for dy in shocks])
    dur_only = P0 * (1.0 - dur * shocks)
    dur_conv = P0 * (1.0 - dur * shocks + 0.5 * conv * shocks ** 2)
    err_200bp_dur = abs(exact_p[-1] - dur_only[-1])
    err_200bp_conv = abs(exact_p[-1] - dur_conv[-1])

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(mats, par_y * 100, "o-", color=BLUE, ms=4, lw=1.6, label="Taux au pair (US Treasury)")
    ax1.plot(z_t, z_r * 100, color=GOLD, lw=2.0, label="Zéro-coupon bootstrappé")
    ax1.plot(fwd_t, fwd_r * 100, color=GREEN, ls="--", lw=1.4, label="Forward 6M implicite")
    ax1.set_title(f"Courbe US Treasury ({date_str})")
    ax1.set_xlabel("Maturité (années)")
    ax1.set_ylabel("Taux (%)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    ax2.plot(shocks * 1e4, exact_p, color=GOLD, lw=2.2, label="Repricing exact")
    ax2.plot(shocks * 1e4, dur_only, color=CORAL, ls="--", lw=1.5, label=f"Duration seule (D={dur:.2f}a)")
    ax2.plot(shocks * 1e4, dur_conv, color=GREEN, ls=":", lw=2.0, label=f"Duration + Convexité (C={conv:.1f})")
    ax2.set_title("Sensibilité Obligation 10Y (±200 pb)")
    ax2.set_xlabel("Choc parallèle (pb)")
    ax2.set_ylabel("Prix (% du pair)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=8)
    chart = save_chart(fig, 4)

    return {
        "chapter": 4,
        "title_fr": "Marchés de Taux : Bootstrap Zéro-Coupon US Treasury, Forward & Convexité",
        "title_en": "Interest Rates: US Treasury Zero-Curve Bootstrap, Forwards & Convexity",
        "data_date": date_str,
        "source": "U.S. Dept. of the Treasury Daily Par Yield Curve",
        "metrics": {
            "2Y / 10Y / 30Y Par": f"{np.interp(2,mats,par_y)*100:.2f}% / {y10*100:.2f}% / {np.interp(30,mats,par_y)*100:.2f}%",
            "Zéro 10Y / Fwd 5Y5Y": f"{np.interp(10,z_t,z_r)*100:.2f}% / {(10*np.interp(10,z_t,z_r)-5*np.interp(5,z_t,z_r))/5*100:.2f}%",
            "Duration / Convexité 10Y": f"{dur:.2f} ans / {conv:.1f}",
            "DV01 (par 100$ nominal)": f"${dv01:.4f}",
            "Erreur à +200 pb (Dur vs Dur+Conv)": f"{err_200bp_dur:.2f}$ → {err_200bp_conv:.3f}$",
        },
        "takeaway_fr": "La convexité divise par plus de 15 l'erreur d'approximation sur un choc de 200 pb — cœur du suivi des OCI obligataires en ALM.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
