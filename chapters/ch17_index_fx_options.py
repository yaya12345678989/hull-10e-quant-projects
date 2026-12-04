"""Chapitre 17 — Options sur indices & devises : Garman-Kohlhagen (EUR/USD) & Assurance de portefeuille S&P 500."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_fred, bsm_price, bsm_greeks, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    eurusd = load_fred("EURUSD_FRED")
    sofr = float(load_fred("SOFR").iloc[-1]) / 100.0
    estr = float(load_fred("ECB_ESTR").iloc[-1]) / 100.0
    sp = load_fred("SP500_FRED")
    vix = float(load_fred("VIX").iloc[-1]) / 100.0

    S_fx = float(eurusd.iloc[-1])
    sig_fx = float(np.log(eurusd / eurusd.shift(1)).dropna().tail(252).std() * np.sqrt(252))
    T = 1.0
    F_fx = S_fx * np.exp((sofr - estr) * T)

    # Garman-Kohlhagen EUR/USD options across deltas (25D Put, ATM, 25D Call)
    K_grid = np.linspace(S_fx * 0.90, S_fx * 1.10, 81)
    gk_calls = [bsm_price(S_fx, K, T, sofr, sig_fx, q=estr, opt="call") for K in K_grid]
    gk_puts = [bsm_price(S_fx, K, T, sofr, sig_fx, q=estr, opt="put") for K in K_grid]

    # Verify FX Call-Put equivalence: Call on EUR in USD == K * Put on USD in EUR (scaled by S0)
    K_test = F_fx
    c_eur_in_usd = bsm_price(S_fx, K_test, T, sofr, sig_fx, q=estr, opt="call")
    p_usd_in_eur = bsm_price(1.0 / S_fx, 1.0 / K_test, T, estr, sig_fx, q=sofr, opt="put")
    sym_err = abs(c_eur_in_usd - S_fx * K_test * p_usd_in_eur)

    # S&P 500 Portfolio Insurance: $25M equity fund with beta=1.15 insured at 95% floor for 6M
    S_sp = float(sp.iloc[-1])
    port_val = 25_000_000.0
    beta = 1.15
    q_sp = 0.0135
    # With beta=1.15, a -5% portfolio loss corresponds to a -5%/1.15 = -4.35% index move
    K_ins = S_sp * (1.0 - 0.05 / beta)
    put_idx = bsm_price(S_sp, K_ins, 0.5, sofr, vix, q=q_sp, opt="put")
    n_puts = beta * port_val / S_sp
    ins_cost = n_puts * put_idx

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(K_grid, np.array(gk_calls) / S_fx * 100, color=GOLD, lw=2.0, label="Call EUR/USD 1Y (% spot)")
    ax1.plot(K_grid, np.array(gk_puts) / S_fx * 100, color=BLUE, lw=2.0, label="Put EUR/USD 1Y (% spot)")
    ax1.axvline(F_fx, color=GREEN, ls="--", lw=1.1, label=f"Forward 1Y ({F_fx:.4f})")
    ax1.set_title("Garman-Kohlhagen EUR/USD (1Y)")
    ax1.set_xlabel("Strike EUR/USD")
    ax1.set_ylabel("Prime (% du spot)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    mkt_chg = np.linspace(-0.20, 0.20, 120)
    port_unhedged = port_val * (1.0 + beta * mkt_chg) / 1e6
    port_insured = (port_val * (1.0 + beta * mkt_chg) + n_puts * np.maximum(K_ins - S_sp * (1.0 + mkt_chg), 0.0) - ins_cost) / 1e6
    ax2.plot(mkt_chg * 100, port_unhedged, color=CORAL, ls="--", lw=1.5, label="Portefeuille β=1,15 nu")
    ax2.plot(mkt_chg * 100, port_insured, color=GOLD, lw=2.2, label=f"Assuré Put S&P 500 (coût {ins_cost/port_val*100:.2f}%)")
    ax2.set_title("Assurance de Portefeuille 25 M$ (Plancher 95%)")
    ax2.set_xlabel("Variation S&P 500 à 6M (%)")
    ax2.set_ylabel("Valeur finale (M$)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=8)
    chart = save_chart(fig, 17)

    return {
        "chapter": 17,
        "title_fr": "Options Indices & Devises : Garman-Kohlhagen (EUR/USD) & Assurance Portefeuille",
        "title_en": "Options on Stock Indices & Currencies: Garman-Kohlhagen FX & Portfolio Insurance",
        "data_date": str(eurusd.index[-1])[:10],
        "source": "FRED (DEXUSEU, SOFR, ECB €STR, SP500, VIXCLS)",
        "metrics": {
            "EUR/USD Spot / Fwd 1Y": f"{S_fx:.4f} / {F_fx:.4f} (vol {sig_fx*100:.2f}%)",
            "Call EUR/USD ATM 1Y": f"{c_eur_in_usd/S_fx*100:.2f}% du nominal",
            "Symétrie Call EUR / Put USD": f"Erreur {sym_err:.2e} (exacte)",
            "Assurance fonds 25 M$ (β=1,15)": f"Coût {ins_cost/1e3:.0f} k$ ({ins_cost/port_val*100:.2f}%)",
        },
        "takeaway_fr": "En FX, un Call EUR contre USD est mathématiquement identique à un Put USD contre EUR ; en actions, l'assurance par Puts indiciels ajuste le nombre d'options par le bêta.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
