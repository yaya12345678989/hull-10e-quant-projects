"""Chapitre 03 — Couverture par futures : cross-hedging kérosène aérien (Jet Fuel) par Heating Oil / WTI / Brent (FRED)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from quant_core import load_fred, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    jet = load_fred("JETFUEL")     # $/gal US Gulf Coast Kerosene-Type Jet Fuel
    ho = load_fred("HEATOIL")      # $/gal NY Harbor No. 2 Heating Oil
    wti = load_fred("WTI_SPOT") / 42.0      # Convert $/bbl -> $/gal
    brent = load_fred("BRENT_SPOT") / 42.0  # Convert $/bbl -> $/gal

    df = pd.concat([jet.rename("jet"), ho.rename("ho"), wti.rename("wti"), brent.rename("brent")], axis=1).dropna()
    # Monthly (21-day) changes matching airline fuel hedging horizon
    d = df.diff(21).dropna()

    results = {}
    for proxy, label in [("ho", "Heating Oil"), ("wti", "WTI Crude"), ("brent", "Brent Crude")]:
        ds = d["jet"].values
        dfut = d[proxy].values
        cov = np.cov(ds, dfut, ddof=1)
        h_star = cov[0, 1] / cov[1, 1]
        corr = np.corrcoef(ds, dfut)[0, 1]
        r2 = corr ** 2
        var_red = (1.0 - np.var(ds - h_star * dfut) / np.var(ds)) * 100.0
        results[proxy] = {"label": label, "h": float(h_star), "rho": float(corr), "r2": float(r2), "var_red": float(var_red)}

    # Airline consuming 2,000,000 gallons in 1 month; CME Heating Oil contract = 42,000 gallons
    exposure_gal = 2_000_000.0
    contract_gal = 42_000.0
    best = results["ho"]
    n_opt = best["h"] * exposure_gal / contract_gal

    fig, (ax1, ax2) = new_figure(figsize=(9.5, 4.6), nrows=1, ncols=2)
    ax1.scatter(d["ho"], d["jet"], alpha=0.35, s=14, color=BLUE, label="Variations 1M réelles")
    xs = np.linspace(d["ho"].min(), d["ho"].max(), 80)
    ax1.plot(xs, best["h"] * xs, color=GOLD, lw=2.2, label=f"OLS h* = {best['h']:.3f} (R²={best['r2']:.2f})")
    ax1.set_title("Cross-Hedge Jet Fuel vs Heating Oil (FRED)")
    ax1.set_xlabel("Δ Heating Oil 1M ($/gal)")
    ax1.set_ylabel("Δ Jet Fuel 1M ($/gal)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    labels = [results[k]["label"] for k in ["ho", "wti", "brent"]]
    r2s = [results[k]["var_red"] for k in ["ho", "wti", "brent"]]
    bars = ax2.bar(labels, r2s, color=[GOLD, BLUE, GREEN], width=0.52)
    for b, val in zip(bars, r2s):
        ax2.text(b.get_x() + b.get_width() / 2, val + 1.5, f"{val:.1f}%", ha="center", color=INK, fontsize=9)
    ax2.set_ylim(0, 105)
    ax2.set_title("Réduction de variance par proxy")
    ax2.set_ylabel("Variance réduite (%)")
    chart = save_chart(fig, 3)

    return {
        "chapter": 3,
        "title_fr": "Couverture par Futures : Cross-Hedging Kérosène (Jet Fuel vs Heating Oil/WTI)",
        "title_en": "Hedging Strategies: Airline Jet Fuel Cross-Hedge (Real FRED Energy Data)",
        "data_date": str(df.index[-1])[:10],
        "source": "FRED (DJFUELUSGULF, DHOILNYH, DCOILWTICO, DCOILBRENTEU)",
        "metrics": {
            "h* Heating Oil": f"{results['ho']['h']:.3f} (ρ={results['ho']['rho']:.3f}, R²={results['ho']['r2']*100:.1f}%)",
            "h* WTI / Brent": f"{results['wti']['h']:.3f} (R²={results['wti']['r2']*100:.1f}%) / {results['brent']['h']:.3f} (R²={results['brent']['r2']*100:.1f}%)",
            "Exposition compagnie": "2 000 000 gal",
            "Contrats HO optimaux": f"{round(n_opt)} contrats (exact {n_opt:.1f})",
            "Risque de base résiduel": f"{(1-results['ho']['r2'])*100:.1f}% de variance",
        },
        "takeaway_fr": "Le Heating Oil surclasse WTI et Brent pour couvrir le Jet Fuel en minimisant le risque de base — cas d'école de couverture corporate.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
