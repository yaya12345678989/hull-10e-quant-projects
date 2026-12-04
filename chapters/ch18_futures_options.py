"""Chapitre 18 — Options sur futures : Modèle de Black-76 & prime d'exercice anticipé sur WTI Crude Oil."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, black76_price, crr_binomial, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    wti = load_fred("WTI_SPOT")
    wti = wti[wti > 0]
    r = float(load_fred("DGS1").iloc[-1]) / 100.0
    F0 = float(wti.iloc[-1])
    rets = np.log(wti / wti.shift(1)).dropna()
    sig = float(rets.tail(252).std() * np.sqrt(252))
    date_str = str(wti.index[-1])[:10]
    T = 1.0

    strikes = np.linspace(F0 * 0.70, F0 * 1.30, 35)
    eur_calls = np.array([black76_price(F0, K, T, r, sig, "call") for K in strikes])
    # Futures option = BSM with q = r -> BOTH American Call AND American Put can be exercised early!
    amr_calls = np.array([crr_binomial(F0, K, T, r, sig, N=120, q=r, opt="call", american=True) for K in strikes])
    eur_puts = np.array([black76_price(F0, K, T, r, sig, "put") for K in strikes])
    amr_puts = np.array([crr_binomial(F0, K, T, r, sig, N=120, q=r, opt="put", american=True) for K in strikes])

    prem_call_itm = amr_calls[5] - eur_calls[5]
    prem_put_itm = amr_puts[-6] - eur_puts[-6]

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(strikes, amr_calls, color=GOLD, lw=2.2, label="Call Américain sur Future WTI")
    ax1.plot(strikes, eur_calls, color=BLUE, ls="--", lw=1.6, label="Call Européen Black-76")
    ax1.set_title(f"Black-76 vs Américain — WTI ${F0:.2f} (σ={sig*100:.1f}%)")
    ax1.set_xlabel("Strike ($/bbl)")
    ax1.set_ylabel("Prime ($/bbl)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    ax2.plot(strikes, amr_calls - eur_calls, color=GOLD, lw=2.0, label="Prime anticipée Call (ITM bas)")
    ax2.plot(strikes, amr_puts - eur_puts, color=CORAL, lw=2.0, label="Prime anticipée Put (ITM haut)")
    ax2.axvline(F0, color=GREEN, ls=":", lw=1.1, label=f"F0 = ${F0:.2f}")
    ax2.set_title("Exercice Anticipé Symétrique (q = r sur Futures)")
    ax2.set_xlabel("Strike ($/bbl)")
    ax2.set_ylabel("Écart Américain - Européen ($/bbl)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=8)
    chart = save_chart(fig, 18)

    return {
        "chapter": 18,
        "title_fr": "Options sur Futures : Modèle Black-76 & Exercice Anticipé Symétrique (WTI)",
        "title_en": "Futures Options & Black-76: WTI Pricing & Symmetric Early Exercise Premium",
        "data_date": date_str,
        "source": "FRED (DCOILWTICO, DGS1)",
        "metrics": {
            "WTI Future proxy / Vol 1Y": f"${F0:.2f} / {sig*100:.1f}%",
            "Call ATM 1Y Black-76": f"${black76_price(F0, F0, T, r, sig, 'call'):.2f}/bbl",
            "Prime anticipée Call ITM": f"+${prem_call_itm:.2f}/bbl",
            "Prime anticipée Put ITM": f"+${prem_put_itm:.2f}/bbl",
        },
        "takeaway_fr": "Contrairement aux actions sans dividende, un Call américain sur future (q = r) possède une vraie prime d'exercice anticipé symétrique à celle du Put.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
