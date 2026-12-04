"""Chapitre 36 — Options réelles : Option de Différer, Étendre & Abandonner un projet énergétique indexé WTI."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, crr_binomial, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    wti = load_fred("WTI_SPOT")
    wti = wti[wti > 0]
    r5 = float(load_fred("DGS5").iloc[-1]) / 100.0
    sig_oil = float(np.log(wti / wti.shift(1)).dropna().tail(252).std() * np.sqrt(252))
    date_str = str(wti.index[-1])[:10]

    # Energy project with present value of operating cash flows V0 = $95M, Capex I = $100M
    # Static NPV = -$5M (rejected under naive DCF!)
    V0 = 95.0
    capex = 100.0
    T_defer = 3.0  # 3-year license allowing to delay investment
    conv_yield = 0.04  # convenience yield / cashflow leakage for waiting

    static_npv = V0 - capex
    # 1. Option to Defer (American Call on project value V with strike Capex)
    val_defer = crr_binomial(V0, capex, T_defer, r5, sig_oil, N=150, q=conv_yield, opt="call", american=True)
    # 2. Option to Abandon at Salvage Value $75M (American Put on active project over 5Y)
    val_abandon = crr_binomial(V0, 75.0, 5.0, r5, sig_oil, N=150, q=conv_yield, opt="put", american=True)
    # 3. Option to Expand (+40% capacity for $35M extra Capex over 5Y)
    val_expand = 0.40 * crr_binomial(V0, 35.0 / 0.40, 5.0, r5, sig_oil, N=150, q=conv_yield, opt="call", american=True)
    expanded_npv = static_npv + val_abandon + val_expand

    # Sensitivity of Deferral Option vs Volatility
    vols = np.linspace(0.10, 0.55, 25)
    defer_curve = [crr_binomial(V0, capex, T_defer, r5, s, N=100, q=conv_yield, opt="call", american=True) for s in vols]

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    cats = ["VAN Statique\n(DCF naïf)", "Option de\nDifférer (3a)", "Option\nAbandon (75M)", "VAN Augmentée\n(Actif + Flex.)"]
    vals = [static_npv, val_defer, val_abandon, expanded_npv]
    cols = [CORAL, GOLD, BLUE, GREEN]
    bars = ax1.bar(cats, vals, color=cols, width=0.52)
    ax1.axhline(0, color=INK, lw=0.7, alpha=0.5)
    for b, v in zip(bars, vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + (1.2 if v >= 0 else -3.0), f"{v:+.1f} M$", ha="center", color=INK, fontsize=8.5)
    ax1.set_title("VAN Statique vs Options Réelles (Capex 100 M$)")
    ax1.set_ylabel("Valeur (M$)")

    ax2.plot(vols * 100, defer_curve, color=GOLD, lw=2.2, label="Valeur de l'option d'attente (3a)")
    ax2.axvline(sig_oil * 100, color=GREEN, ls="--", lw=1.3, label=f"Vol réelle WTI ({sig_oil*100:.1f}%)")
    ax2.set_title("Impact de l'Incertitude (Vol WTI) sur la Flexibilité")
    ax2.set_xlabel("Volatilité du projet (%)")
    ax2.set_ylabel("Valeur optionnelle (M$)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=8)
    chart = save_chart(fig, 36)

    return {
        "chapter": 36,
        "title_fr": "Options Réelles : Différer, Étendre & Abandonner un Projet Énergie (WTI)",
        "title_en": "Real Options: Delay, Expand & Abandon Valuation on WTI Energy Project",
        "data_date": date_str,
        "source": "FRED (DCOILWTICO, DGS5)",
        "metrics": {
            "Volatilité WTI 1Y / Taux 5Y": f"{sig_oil*100:.1f}% / {r5*100:.2f}%",
            "VAN Statique (DCF naïf)": f"{static_npv:+.1f} M$ (rejeté à tort)",
            "Option de Différer (licence 3a)": f"+{val_defer:.1f} M$",
            "Option Abandon (75 M$) / Expansion": f"+{val_abandon:.1f} M$ / +{val_expand:.1f} M$ → VAN totale {expanded_npv:+.1f} M$",
        },
        "takeaway_fr": "Contrairement au DCF statique qui pénalise l'incertitude, les options réelles montrent que la volatilité crée de la valeur dès que le management dispose d'une flexibilité asymétrique.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
