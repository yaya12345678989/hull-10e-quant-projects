"""Chapitre 02 — Marchés de futures : appel de marge quotidien (Mark-to-Market) sur WTI Crude Oil (FRED)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, new_figure, save_chart, GOLD, BLUE, CORAL, GREEN, INK


def run():
    wti = load_fred("WTI_SPOT").tail(252)  # Last 1Y real daily WTI moves
    n_contracts = 10
    contract_size = 1000  # 1,000 barrels per CME CL contract
    init_margin = 6_500.0 * n_contracts
    maint_margin = 5_900.0 * n_contracts

    prices = wti.values
    dates = wti.index
    balance = init_margin
    balances = [balance]
    margin_calls = []
    cum_pnl = [0.0]

    for i in range(1, len(prices)):
        daily_pnl = n_contracts * contract_size * (prices[i] - prices[i - 1])
        balance += daily_pnl
        cum_pnl.append(cum_pnl[-1] + daily_pnl)
        if balance < maint_margin:
            top_up = init_margin - balance
            margin_calls.append((str(dates[i])[:10], float(top_up)))
            balance = init_margin
        balances.append(balance)

    total_calls = sum(x[1] for x in margin_calls)
    fig, (ax1, ax2) = new_figure(figsize=(9.5, 5.4), nrows=2, ncols=1)
    ax1.plot(dates, prices, color=GOLD, lw=1.6, label="WTI Spot ($/bbl)")
    ax1.set_title("Ch. 02 — Mark-to-Market Quotidien & Appels de Marge (10 contrats WTI, 10 000 bbl)")
    ax1.set_ylabel("WTI ($/bbl)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8.5)

    ax2.plot(dates, np.array(balances) / 1e3, color=BLUE, lw=1.6, label="Compte de marge (k$)")
    ax2.axhline(init_margin / 1e3, color=GREEN, ls="--", lw=1.0, label=f"Marge initiale ({init_margin/1e3:.0f} k$)")
    ax2.axhline(maint_margin / 1e3, color=CORAL, ls="--", lw=1.0, label=f"Marge de maintenance ({maint_margin/1e3:.0f} k$)")
    ax2.set_ylabel("Solde marge (k$)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=8.5)
    chart = save_chart(fig, 2)

    return {
        "chapter": 2,
        "title_fr": "Marchés de Futures : Moteur de Mark-to-Market & Appels de Marge WTI",
        "title_en": "Futures Markets: Daily Mark-to-Market & Margin Call Engine on WTI",
        "data_date": str(dates[-1])[:10],
        "source": "FRED (DCOILWTICO — WTI Daily)",
        "metrics": {
            "Position": "Long 10 contrats (10 000 bbl)",
            "WTI début → fin": f"${prices[0]:.2f} → ${prices[-1]:.2f}",
            "P&L cumulé 1Y": f"{cum_pnl[-1]/1e3:+.1f} k$",
            "Nombre d'appels de marge": str(len(margin_calls)),
            "Cash mobilisé en appels": f"{total_calls/1e3:.1f} k$",
            "Max perte journalière": f"{np.min(np.diff(prices))*n_contracts*contract_size/1e3:.1f} k$",
        },
        "takeaway_fr": "Même sur une position rentable ou neutre à terme, le risque de liquidité des appels de marge quotidiens doit être dimensionné dès l'entrée.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
