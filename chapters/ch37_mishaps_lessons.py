"""Chapitre 37 — Mésaventures & Leçons : Reproduction quantitative de Metallgesellschaft (Stack-and-Roll) & LTCM."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from quant_core import load_fred, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    # 1. Metallgesellschaft (1993) Funding Liquidity Squeeze reproduced on REAL 2022–2026 WTI Drawdown!
    # MG sold long-term 10Y fixed-price oil delivery contracts (150M bbl) and hedged 1-for-1 with short-term rolling futures.
    wti = load_fred("WTI_SPOT")
    # Peak-to-trough WTI drop in real 2022-2026 sample
    peak_idx = wti.idxmax()
    post_peak = wti.loc[peak_idx:]
    trough_idx = post_peak.idxmin()
    p_peak = float(wti.loc[peak_idx])
    p_trough = float(post_peak.loc[trough_idx])
    notional_bbl = 50_000_000.0  # 50M barrels stack-and-roll hedge
    # Immediate cash variation margin drain on long futures during oil plunge (even while long-term OTC gain is unrealized!)
    margin_drain_series = (post_peak - p_peak) * notional_bbl / 1e9  # $ Billions
    max_cash_drain = float(margin_drain_series.min())

    # 2. LTCM (1998) Stress: Credit Spread Blowout (HY OAS spike) + 25x Leverage Equity Wipeout Check
    hy = load_fred("HY_OAS")
    hy_min = float(hy.min())
    hy_max = float(hy.max())
    max_widening_bps = (hy_max - hy_min) * 100.0
    # 25x leveraged spread-convergence fund with 4Y spread duration -> 100 bps widening = 25 * 4% = -100% equity!
    spread_dur = 4.0
    levs = np.array([3, 5, 10, 15, 25])
    dd_200bp = -np.minimum(levs * spread_dur * 0.02 * 100.0, 100.0)  # % equity loss on +200 bp credit shock

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(margin_drain_series.index, margin_drain_series.values, color=CORAL, lw=1.8, label="Sortie cash cumulée (Mds $)")
    ax1.fill_between(margin_drain_series.index, margin_drain_series.values, 0, color=CORAL, alpha=0.18)
    ax1.set_title(f"Effet Metallgesellschaft (50M bbl, pic ${p_peak:.0f} → ${p_trough:.0f})")
    ax1.set_ylabel("Appels de marge cash (Md$)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    bars = ax2.bar([f"{l}x" for l in levs], -dd_200bp, color=[GREEN, BLUE, GOLD, CORAL, "#d63031"], width=0.52)
    for b, v in zip(bars, -dd_200bp):
        ax2.text(b.get_x() + b.get_width() / 2, v + 2.0, f"-{v:.0f}%", ha="center", color=INK, fontsize=8.5)
    ax2.set_ylim(0, 115)
    ax2.set_title("Effet LTCM : Perte Fonds Propres sur Choc +200 pb Crédit")
    ax2.set_xlabel("Effet de levier")
    ax2.set_ylabel("Perte de capital (%)")
    chart = save_chart(fig, 37)

    return {
        "chapter": 37,
        "title_fr": "Mésaventures & Leçons : Crise de Liquidité Metallgesellschaft & Levier LTCM",
        "title_en": "Derivatives Mishaps & Lessons: Metallgesellschaft Liquidity Squeeze & LTCM Leverage",
        "data_date": str(wti.index[-1])[:10],
        "source": "FRED (DCOILWTICO, BAMLH0A0HYM2 2020–2026)",
        "metrics": {
            "Chute réelle WTI pic → creux": f"${p_peak:.2f} → ${p_trough:.2f} (-{(1-p_trough/p_peak)*100:.0f}%)",
            "Drain de marge Stack-and-Roll (50M bbl)": f"{max_cash_drain:.2f} Md$ de cash immédiat",
            "Écartement max HY OAS (2020–2026)": f"{hy_min*100:.0f} pb → {hy_max*100:.0f} pb (+{max_widening_bps:.0f} pb)",
            "Choc +200 pb à levier 25x (LTCM)": "Perte 100 % des fonds propres (ruine)",
        },
        "takeaway_fr": "Une couverture économiquement neutre (Metallgesellschaft) tue par asymétrie de liquidité (cash immédiat vs gain différé) ; le levier excessif transforme un choc de corrélation temporaire en faillite (LTCM).",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
