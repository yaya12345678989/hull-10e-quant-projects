"""Chapitre 30 — Ajustements de convexité (CMS), de timing & Option Quanto Nikkei 225 payée en USD (FRED)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from quant_core import load_fred, load_treasury_curve, bootstrap_zero_curve, bsm_price, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    date_str, mats, par_y = load_treasury_curve()
    z_t, z_r, _ = bootstrap_zero_curve(mats, par_y)
    nikkei = load_fred("NIKKEI")
    usdjpy = load_fred("USDJPY_FRED")

    # 1. CMS Convexity Adjustment (Hull formula): E[y_T] = y0 - 0.5 * y0^2 * sig_y^2 * T * (G''/G')
    # For a 5Y swap paid at T = 5Y (CMS5Y resetting at T=5Y)
    T_cms = 5.0
    sw_dur = 4.4
    y0 = float(np.interp(5.0, mats, par_y))
    sig_y = 0.22
    # Bond price function G(y) = sum(0.5*y0/(1+y/2)^k) + 1/(1+y/2)^10
    def G_bond(y):
        k = np.arange(1, 11)
        return float(np.sum((0.5 * y0) / ((1 + y / 2) ** k)) + 1.0 / ((1 + y / 2) ** 10))
    eps = 1e-4
    Gp = (G_bond(y0 + eps) - G_bond(y0 - eps)) / (2 * eps)
    Gpp = (G_bond(y0 + eps) - 2 * G_bond(y0) + G_bond(y0 - eps)) / (eps ** 2)
    cms_adj = -0.5 * (y0 ** 2) * (sig_y ** 2) * T_cms * (Gpp / Gp)  # positive convexity adjustment!
    cms_rate = y0 + cms_adj

    # 2. Real Quanto Call on Nikkei 225 paid in USD (fixed FX rate) using REAL FRED Nikkei & USD/JPY correlation!
    df = pd.concat([nikkei.rename("nk"), usdjpy.rename("usdjpy")], axis=1).dropna()
    # Note: Quanto drift uses correlation between Nikkei and JPY/USD (= 1 / USDJPY)!
    jpyusd = 1.0 / df["usdjpy"]
    r_nk = np.log(df["nk"] / df["nk"].shift(1)).dropna().tail(252)
    r_fx = np.log(jpyusd / jpyusd.shift(1)).dropna().tail(252)
    aligned = pd.concat([r_nk.rename("nk"), r_fx.rename("fx")], axis=1).dropna()

    sig_nk = float(aligned["nk"].std() * np.sqrt(252))
    sig_fx = float(aligned["fx"].std() * np.sqrt(252))
    rho_nk_jpyusd = float(aligned["nk"].corr(aligned["fx"]))  # typically negative (weak yen -> strong Nikkei!)
    r_usd = float(np.interp(1.0, z_t, z_r))
    r_jpy = 0.005  # BoJ short rate proxy
    q_nk = 0.018

    # Quanto effective dividend yield: q_quanto = r_usd - (r_jpy - q_nk - rho * sig_nk * sig_fx)
    # Wait: under USD Q-measure, drift of Nikkei is r_jpy - q_nk - rho(S, JPYUSD) * sig_nk * sig_fx
    quanto_drift = r_jpy - q_nk - rho_nk_jpyusd * sig_nk * sig_fx
    q_eff = r_usd - quanto_drift

    S_nk = float(nikkei.iloc[-1])
    T_q = 1.0
    p_jpy_native = bsm_price(S_nk, S_nk, T_q, r_jpy, sig_nk, q_nk, "call") / S_nk * 100.0
    p_quanto_usd = bsm_price(S_nk, S_nk, T_q, r_usd, sig_nk, q_eff, "call") / S_nk * 100.0

    # Sensitivity of Quanto Call price to rho(Nikkei, JPY/USD)
    rhos = np.linspace(-0.7, 0.7, 41)
    q_prices = []
    for rh in rhos:
        qe = r_usd - (r_jpy - q_nk - rh * sig_nk * sig_fx)
        q_prices.append(bsm_price(S_nk, S_nk, T_q, r_usd, sig_nk, qe, "call") / S_nk * 100.0)

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ts = np.linspace(1, 15, 30)
    adjs_bps = [-0.5 * (y0 ** 2) * (sig_y ** 2) * t * (Gpp / Gp) * 1e4 for t in ts]
    ax1.plot(ts, adjs_bps, color=GOLD, lw=2.2, label="Ajustement de convexité CMS 5Y (pb)")
    ax1.scatter([5.0], [cms_adj * 1e4], color=CORAL, s=50, zorder=5)
    ax1.set_title("Ajustement de Convexité CMS 5Y (Hull)")
    ax1.set_xlabel("Date de fixing T (années)")
    ax1.set_ylabel("Ajustement (pb)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    ax2.plot(rhos, q_prices, color=BLUE, lw=2.2, label="Call Quanto Nikkei 1Y (% nominal)")
    ax2.axvline(rho_nk_jpyusd, color=GREEN, ls="--", lw=1.3, label=f"ρ réelle Nikkei/JPYUSD ({rho_nk_jpyusd:+.2f})")
    ax2.scatter([rho_nk_jpyusd], [p_quanto_usd], color=GOLD, s=55, zorder=5)
    ax2.set_title("Call Quanto Nikkei 225 en USD vs Corrélation FX")
    ax2.set_xlabel("Corrélation ρ(Nikkei, JPY/USD)")
    ax2.set_ylabel("Prime (% du nominal)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=7.8)
    chart = save_chart(fig, 30)

    return {
        "chapter": 30,
        "title_fr": "Convexité, Timing & Quantos : Ajustement CMS 5Y & Call Quanto Nikkei en USD",
        "title_en": "Convexity, Timing & Quantos: CMS Convexity Adjustment & Nikkei USD Quanto",
        "data_date": str(nikkei.index[-1])[:10],
        "source": "FRED (NIKKEI225, DEXJPUS) + US Treasury Curve",
        "metrics": {
            "Ajustement Convexité CMS 5Y (T=5a)": f"+{cms_adj*1e4:.1f} pb ({y0*100:.2f}% → {cms_rate*100:.2f}%)",
            "Nikkei 225 / USDJPY": f"{S_nk:,.0f} / {float(usdjpy.iloc[-1]):.2f}",
            "Corrélation réelle ρ(Nikkei, JPY/USD)": f"{rho_nk_jpyusd:+.3f} (vol NK {sig_nk*100:.1f}%, FX {sig_fx*100:.1f}%)",
            "Call Natif JPY vs Call Quanto USD": f"{p_jpy_native:.2f}% vs {p_quanto_usd:.2f}%",
        },
        "takeaway_fr": "La corrélation négative Nikkei/Yen augmente le drift quanto (-ρ·σ_S·σ_FX > 0) et renchérit mécaniquement un Call Nikkei quanto en USD.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
