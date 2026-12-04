"""Chapitre 31 — Modèles de taux court d'équilibre : Vasicek & CIR calibrés sur le T-Bill 3M US (2020–2026)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, load_treasury_curve, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def vasicek_yield(T, r0, a, b, sig):
    B = (1.0 - np.exp(-a * T)) / a
    A = np.exp((B - T) * (a ** 2 * b - 0.5 * sig ** 2) / (a ** 2) - (sig ** 2 * B ** 2) / (4.0 * a))
    P = A * np.exp(-B * r0)
    return float(-np.log(P) / T)


def cir_yield(T, r0, a, b, sig):
    gamma = np.sqrt(a ** 2 + 2.0 * sig ** 2)
    eg = np.exp(gamma * T) - 1.0
    denom = (gamma + a) * eg + 2.0 * gamma
    B = 2.0 * eg / denom
    A = ((2.0 * gamma * np.exp((a + gamma) * T / 2.0)) / denom) ** (2.0 * a * b / (sig ** 2))
    P = A * np.exp(-B * r0)
    return float(-np.log(P) / T)


def run():
    r3m = load_fred("DGS3MO") / 100.0
    date_str, mats, par_y = load_treasury_curve()

    # Estimate AR(1) / Ornstein-Uhlenbeck parameters on real daily DGS3MO (2020-2026)
    dt = 1.0 / 252.0
    x = r3m.values[:-1]
    y = r3m.values[1:]
    slope, intercept = np.polyfit(x, y, 1)
    a_est = max(-np.log(max(min(slope, 0.9995), 0.5)) / dt, 0.08)
    b_est = float(intercept / max(1.0 - slope, 1e-4))
    b_est = float(np.clip(b_est, 0.02, 0.065))
    resid = y - (slope * x + intercept)
    sig_vas = float(np.std(resid, ddof=1) / np.sqrt(dt))
    sig_cir = float(np.std(resid / np.sqrt(np.maximum(x, 0.002)), ddof=1) / np.sqrt(dt))
    feller_ratio = (2.0 * a_est * b_est) / (sig_cir ** 2)

    r0 = float(r3m.iloc[-1])
    t_grid = np.linspace(0.25, 30.0, 60)
    y_vas = [vasicek_yield(t, r0, a_est, b_est, sig_vas) * 100 for t in t_grid]
    y_cir = [cir_yield(t, r0, a_est, b_est, sig_cir) * 100 for t in t_grid]

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(r3m.index, r3m * 100, color=GOLD, lw=1.6, label="US T-Bill 3M réel (FRED)")
    ax1.axhline(b_est * 100, color=GREEN, ls="--", lw=1.3, label=f"Moyenne long terme b={b_est*100:.2f}%")
    ax1.set_title("Historique Taux Court US (2020–2026)")
    ax1.set_ylabel("Taux 3M (%)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    ax2.plot(mats, par_y * 100, "o-", color=CORAL, ms=4, lw=1.8, label=f"Courbe US réelle ({date_str})")
    ax2.plot(t_grid, y_vas, color=GOLD, lw=2.0, label="Vasicek (équilibre)")
    ax2.plot(t_grid, y_cir, color=BLUE, ls="--", lw=2.0, label="CIR (taux ≥ 0)")
    ax2.set_title("Courbes d'Équilibre vs Marché Réel")
    ax2.set_xlabel("Maturité (années)")
    ax2.set_ylabel("Taux (%)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=8)
    chart = save_chart(fig, 31)

    return {
        "chapter": 31,
        "title_fr": "Modèles de Taux Court : Calibration Vasicek & CIR sur T-Bill 3M (2020–2026)",
        "title_en": "Equilibrium Short-Rate Models: Vasicek & CIR Calibrated to Real US 3M T-Bill",
        "data_date": date_str,
        "source": "FRED (DGS3MO) + U.S. Treasury Yield Curve",
        "metrics": {
            "Paramètres OU estimés": f"a={a_est:.3f}, b={b_est*100:.2f}%, σ_Vas={sig_vas*100:.2f}%",
            "Condition de Feller (CIR)": f"2ab/σ² = {feller_ratio:.2f} ({'respectée' if feller_ratio>1 else 'non respectée'})",
            "10Y Marché vs Vasicek / CIR": f"{np.interp(10,mats,par_y)*100:.2f}% vs {vasicek_yield(10,r0,a_est,b_est,sig_vas)*100:.2f}% / {cir_yield(10,r0,a_est,b_est,sig_cir)*100:.2f}%",
        },
        "takeaway_fr": "Les modèles d'équilibre (Vasicek/CIR) capturent le retour à la moyenne mais ne collent pas exactement à la courbe du jour — d'où le passage aux modèles sans arbitrage (Ch. 32).",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
