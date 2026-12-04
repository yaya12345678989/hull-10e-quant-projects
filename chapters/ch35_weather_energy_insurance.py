"""Chapitre 35 — Dérivés climatiques, énergie & assurance : HDD/CDD réels à Paris (Open-Meteo) & Gaz Naturel Henry Hub."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from quant_core import load_paris_weather, load_fred, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def run():
    wx = load_paris_weather()
    ng = load_fred("NATGAS_SPOT")
    r = float(load_fred("DGS1").iloc[-1]) / 100.0

    # 1. Real Paris Heating Degree Days (HDD = max(18°C - T_mean, 0)) & Cooling Degree Days (CDD = max(T_mean - 18°C, 0))
    wx["year"] = wx["time"].dt.year
    wx["month"] = wx["time"].dt.month
    wx["HDD"] = np.maximum(18.0 - wx["temperature_2m_mean"], 0.0)
    wx["CDD"] = np.maximum(wx["temperature_2m_mean"] - 18.0, 0.0)

    # Winter season (Nov–Mar) cumulative HDD per winter season
    winter = wx[wx["month"].isin([11, 12, 1, 2, 3])].copy()
    winter["season"] = np.where(winter["month"] >= 11, winter["year"] + 1, winter["year"])
    season_hdd = winter.groupby("season")["HDD"].sum()
    # Keep full 5-month seasons
    full_seasons = season_hdd[winter.groupby("season")["HDD"].count() >= 140]
    mean_hdd = float(full_seasons.mean())
    std_hdd = float(full_seasons.std(ddof=1))

    # Historical Burn Analysis + Normal pricing for a Paris Winter HDD Call (Strike = mean_hdd, €5,000/HDD)
    K_hdd = round(mean_hdd, -1)
    tick_eur = 5000.0
    burn_payoffs = np.maximum(full_seasons.values - K_hdd, 0.0) * tick_eur
    rng = np.random.default_rng(35)
    sim_hdd = rng.normal(mean_hdd, max(std_hdd, 60.0), 30000)
    hdd_call_fair = float(np.exp(-r * 0.5) * np.mean(np.maximum(sim_hdd - K_hdd, 0.0)) * tick_eur)

    # 2. Henry Hub Natural Gas mean-reversion (OU on log price) + monthly seasonality
    log_ng = np.log(ng)
    slope, intercept = np.polyfit(log_ng.values[:-1], log_ng.values[1:], 1)
    kappa_ng = max(-np.log(min(max(slope, 0.5), 0.999)) * 252.0, 0.5)
    half_life_days = np.log(2) / (kappa_ng / 252.0)

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    bars = ax1.bar([f"Hiver {y-1}/{str(y)[2:]}" for y in full_seasons.index], full_seasons.values, color=GOLD, width=0.52)
    ax1.axhline(K_hdd, color=CORAL, ls="--", lw=1.4, label=f"Strike Call HDD = {K_hdd:.0f}")
    for b, v in zip(bars, full_seasons.values):
        ax1.text(b.get_x() + b.get_width() / 2, v + 25, f"{v:.0f}", ha="center", color=INK, fontsize=8.5)
    ax1.set_title("HDD Hivernaux Réels à Paris (Base 18°C, Open-Meteo)")
    ax1.set_ylabel("Cumul HDD (Nov–Mar)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    ax2.plot(ng.index, ng.values, color=BLUE, lw=1.2, label=f"Henry Hub Gaz ($/MMBtu, dernier ${ng.iloc[-1]:.2f})")
    ax2.axhline(float(ng.median()), color=GREEN, ls="--", lw=1.2, label=f"Médiane (${ng.median():.2f}) · demi-vie {half_life_days:.0f}j")
    ax2.set_title("Retour à la Moyenne — Gaz Naturel Henry Hub (FRED)")
    ax2.set_ylabel("$/MMBtu")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=7.8)
    chart = save_chart(fig, 35)

    return {
        "chapter": 35,
        "title_fr": "Climat, Énergie & Assurance : Call HDD Hiver Paris (Open-Meteo) & Gaz Naturel",
        "title_en": "Weather, Energy & Insurance: Paris Real HDD Call & Natural Gas Mean Reversion",
        "data_date": str(ng.index[-1])[:10],
        "source": "Open-Meteo Paris (2021–2025) + FRED (DHHNGSP)",
        "metrics": {
            "HDD Hiver Paris (moy. ± σ)": f"{mean_hdd:.0f} ± {std_hdd:.0f} HDD (base 18°C)",
            "Call HDD Paris (5 000 €/HDD)": f"Strike {K_hdd:.0f} → Prime équitable {hdd_call_fair/1e3:.0f} k€",
            "Gaz Henry Hub Spot": f"${float(ng.iloc[-1]):.2f}/MMBtu",
            "Vitesse retour moyenne Gaz (κ)": f"κ={kappa_ng:.2f}/an (demi-vie {half_life_days:.0f} séances)",
        },
        "takeaway_fr": "Les dérivés climatiques (non corrélés aux marchés financiers → prix actuariel pur) couvrent les énergéticiens contre les hivers doux ; l'énergie présente un fort retour à la moyenne.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
