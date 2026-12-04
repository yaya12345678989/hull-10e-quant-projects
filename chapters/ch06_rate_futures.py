"""Chapitre 06 — Futures de taux : Facteur de conversion, Cheapest-to-Deliver (CTD) & couverture duration."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_treasury_curve, bootstrap_zero_curve, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def cme_conversion_factor(coupon: float, years_to_mat: float, std_yield: float = 0.06) -> float:
    """CME 10Y Treasury Note futures conversion factor (6% notional yield, semi-annual)."""
    n = int(round(years_to_mat * 2))
    t = np.arange(1, n + 1)
    c = coupon / 2.0
    pv = np.sum(c / ((1.0 + std_yield / 2.0) ** t)) + 1.0 / ((1.0 + std_yield / 2.0) ** n)
    return float(pv)


def run():
    date_str, mats, par_y = load_treasury_curve()
    z_t, z_r, _ = bootstrap_zero_curve(mats, par_y)

    # Deliverable basket for 10Y US Treasury Note Future (6.5Y to 10Y remaining maturity)
    basket = [
        ("UST 3.50% 6.5Y", 0.035, 6.5),
        ("UST 4.00% 7.0Y", 0.040, 7.0),
        ("UST 4.50% 8.0Y", 0.045, 8.0),
        ("UST 5.00% 9.0Y", 0.050, 9.0),
        ("UST 5.25% 10.0Y", 0.0525, 10.0),
    ]
    T_deliv = 0.25  # 3M futures delivery
    r_repo = float(np.interp(T_deliv, z_t, z_r))

    # Quote futures price implied by lowest delivery cost across basket
    rows = []
    for name, cpn, mat in basket:
        cf_t = np.arange(0.5, mat + 0.01, 0.5)
        dfs = np.exp(-np.interp(cf_t, z_t, z_r) * cf_t)
        dirty = float(np.sum((cpn / 2.0 * 100.0) * dfs) + 100.0 * dfs[-1])
        dur = float(np.sum(cf_t * (cpn / 2.0 * 100.0) * dfs) + mat * 100.0 * dfs[-1]) / dirty
        cf = cme_conversion_factor(cpn, mat - T_deliv)
        # Forward clean price / CF = implied futures price (lowest = CTD)
        fwd_price = dirty * np.exp(r_repo * T_deliv)
        implied_fut = fwd_price / cf
        rows.append({"name": name, "cpn": cpn, "mat": mat, "price": dirty, "dur": dur, "cf": cf, "implied_fut": implied_fut})

    ctd = min(rows, key=lambda x: x["implied_fut"])
    F_ctd = ctd["implied_fut"]
    for r in rows:
        r["net_basis"] = r["price"] * np.exp(r_repo * T_deliv) - F_ctd * r["cf"]

    # Hedge a $50M 7Y bond portfolio (Dur = 6.1Y) with CTD futures ($100k notional each)
    port_val = 50_000_000.0
    port_dur = 6.10
    fut_val = F_ctd * 1000.0  # $100k par * price/100
    n_short = (port_val * port_dur) / (fut_val * ctd["dur"])

    fig, ax = new_figure()
    names = [r["name"] for r in rows]
    imp = [r["implied_fut"] for r in rows]
    colors = [GOLD if r["name"] == ctd["name"] else BLUE for r in rows]
    bars = ax.bar(names, imp, color=colors, width=0.55)
    ax.set_ylim(min(imp) - 1.5, max(imp) + 1.5)
    for b, val in zip(bars, imp):
        ax.text(b.get_x() + b.get_width() / 2, val + 0.18, f"{val:.2f}", ha="center", color=INK, fontsize=8.5)
    ax.set_title(f"Ch. 06 — Panier Livrable Future UST 10Y ({date_str}) · CTD = {ctd['name']}")
    ax.set_ylabel("Prix Future Implicite (Fwd / CF)")
    chart = save_chart(fig, 6)

    return {
        "chapter": 6,
        "title_fr": "Futures de Taux : Facteur de Conversion, CTD & Couverture Duration (UST 10Y)",
        "title_en": "Interest Rate Futures: Conversion Factor, CTD Identification & Duration Hedge",
        "data_date": date_str,
        "source": "U.S. Dept. of the Treasury Yield Curve + CME 6% Convention",
        "metrics": {
            "CTD identifiée": f"{ctd['name']} (CF={ctd['cf']:.4f})",
            "Prix Future CTD": f"{F_ctd:.2f}",
            "Duration CTD": f"{ctd['dur']:.2f} ans",
            "Portefeuille à couvrir": "50 M$ (Duration 6,10 ans)",
            "Contrats à vendre": f"Short {round(n_short)} contrats TY (exact {n_short:.1f})",
        },
        "takeaway_fr": "Sous la convention 6 % du CME, lorsque les taux sont sous 6 %, les obligations de duration courte/coupon élevé tendent à devenir CTD ; la couverture se calibre toujours sur la duration de la CTD.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
