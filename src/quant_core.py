"""
Core quantitative finance engine for all 37 chapters of John C. Hull
(Options, Futures, and Other Derivatives, 10th ed.) on real dated market data.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, Tuple

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib_hull")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
HIST_DIR = DATA_DIR / "history"
OPT_DIR = DATA_DIR / "options"
OUT_DIR = ROOT / "outputs"
CHART_DIR = OUT_DIR / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

# Institutional dark-editorial palette matching Yanis's portfolio
BG = "#0d1119"
PANEL = "#141a24"
INK = "#f4f1ea"
MUTED = "#9ba3b0"
GOLD = "#ffd9b3"
GREEN = "#2ecc8f"
BLUE = "#6bb5e8"
CORAL = "#e8705a"
PURPLE = "#a685e2"


def load_meta() -> dict:
    p = DATA_DIR / "metadata.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def load_history(name: str) -> pd.DataFrame:
    p = HIST_DIR / f"{name}.csv"
    if not p.exists():
        p = HIST_DIR / f"FRED_{name}.csv"
    df = pd.read_csv(p, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index)
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.dropna(subset=["Close"]).sort_index()


def load_fred(name: str) -> pd.Series:
    df = pd.read_csv(HIST_DIR / f"FRED_{name}.csv", index_col=0, parse_dates=True)
    s = pd.to_numeric(df.iloc[:, 0], errors="coerce").dropna().sort_index()
    s.name = name
    return s


def load_paris_weather() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "paris_weather.csv", parse_dates=["time"])
    return df.sort_values("time").reset_index(drop=True)


def load_options(symbol: str = "SPY") -> Tuple[float, pd.DataFrame]:
    meta = load_meta()
    spot = float(meta["options"][symbol]["spot"])
    df = pd.read_csv(OPT_DIR / f"{symbol}_options.csv")
    df["mid"] = np.where((df["bid"] > 0) & (df["ask"] > 0), 0.5 * (df["bid"] + df["ask"]), df["lastPrice"])
    return spot, df


def load_treasury_curve() -> Tuple[str, np.ndarray, np.ndarray]:
    """Return (date_str, maturities_years, par_yields_decimal) from official US Treasury CSV."""
    p = DATA_DIR / "us_treasury_curve.csv"
    if p.exists():
        df = pd.read_csv(p)
        if not df.empty:
            row = df.iloc[0]
            date_str = str(row["Date"])
            col_map = [
                ("1 Mo", 1 / 12), ("2 Mo", 2 / 12), ("3 Mo", 3 / 12), ("4 Mo", 4 / 12),
                ("6 Mo", 6 / 12), ("1 Yr", 1.0), ("2 Yr", 2.0), ("3 Yr", 3.0),
                ("5 Yr", 5.0), ("7 Yr", 7.0), ("10 Yr", 10.0), ("20 Yr", 20.0), ("30 Yr", 30.0),
            ]
            mats, ylds = [], []
            for col, t in col_map:
                if col in df.columns and pd.notna(row[col]):
                    mats.append(t)
                    ylds.append(float(row[col]) / 100.0)
            if len(mats) >= 5:
                return date_str, np.array(mats), np.array(ylds)
    # Fallback to Yahoo Finance Treasury indices cached locally
    irx = load_history("IRX")["Close"].iloc[-1] / 100.0
    fvx = load_history("FVX")["Close"].iloc[-1] / 100.0
    tnx = load_history("TNX")["Close"].iloc[-1] / 100.0
    tyx = load_history("TYX")["Close"].iloc[-1] / 100.0
    d = str(load_history("TNX").index[-1])[:10]
    return d, np.array([0.25, 5.0, 10.0, 30.0]), np.array([irx, fvx, tnx, tyx])


def bootstrap_zero_curve(mats: np.ndarray, par_yields: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Bootstrap continuous zero-coupon rates and discount factors from par Treasury yields
    (semi-annual coupon convention for T >= 1Y, simple yield for T < 1Y).
    """
    grid_t = np.array([0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 20.0, 30.0])
    par_interp = np.interp(grid_t, mats, par_yields)
    # Build semi-annual grid up to 30Y
    sa_t = np.arange(0.5, 30.5, 0.5)
    sa_par = np.interp(sa_t, mats, par_yields)
    dfs = {}
    # Sub-1Y zero from money market / bill
    r_3m = float(np.interp(0.25, mats, par_yields))
    dfs[0.25] = 1.0 / (1.0 + r_3m * 0.25)
    r_6m = float(sa_par[0])
    dfs[0.5] = 1.0 / (1.0 + r_6m * 0.5)
    for i in range(1, len(sa_t)):
        T = float(sa_t[i])
        c = float(sa_par[i]) / 2.0
        pv_coupons = sum(c * dfs[round(0.5 * k, 1)] for k in range(1, i + 1))
        dfs[round(T, 1)] = max((1.0 - pv_coupons) / (1.0 + c), 1e-6)

    out_t = np.array([0.25] + [float(x) for x in sa_t])
    out_df = np.array([dfs[0.25]] + [dfs[round(float(x), 1)] for x in sa_t])
    out_z = -np.log(out_df) / out_t
    return out_t, out_z, out_df


def zero_rate(T: float, z_t: np.ndarray, z_r: np.ndarray) -> float:
    return float(np.interp(T, z_t, z_r))


def disc_factor(T: float, z_t: np.ndarray, z_r: np.ndarray) -> float:
    return float(np.exp(-zero_rate(T, z_t, z_r) * T))


def bsm_price(S: float, K: float, T: float, r: float, sigma: float, q: float = 0.0, opt: str = "call") -> float:
    if T <= 1e-10 or sigma <= 1e-10:
        disc = np.exp(-r * T)
        fwd = S * np.exp((r - q) * T)
        return max(fwd - K, 0.0) * disc if opt == "call" else max(K - fwd, 0.0) * disc
    sqrtT = np.sqrt(T)
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / (sigma * sqrtT)
    d2 = d1 - sigma * sqrtT
    if opt == "call":
        return float(S * np.exp(-q * T) * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2))
    return float(K * np.exp(-r * T) * norm.cdf(-d2) - S * np.exp(-q * T) * norm.cdf(-d1))


def bsm_greeks(S: float, K: float, T: float, r: float, sigma: float, q: float = 0.0, opt: str = "call") -> Dict[str, float]:
    sqrtT = np.sqrt(max(T, 1e-9))
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / (sigma * sqrtT)
    d2 = d1 - sigma * sqrtT
    pdf1 = norm.pdf(d1)
    eq = np.exp(-q * T)
    er = np.exp(-r * T)
    gamma = eq * pdf1 / (S * sigma * sqrtT)
    vega = S * eq * pdf1 * sqrtT  # per 1.00 (100%) vol change
    if opt == "call":
        delta = eq * norm.cdf(d1)
        theta = -(S * eq * pdf1 * sigma) / (2 * sqrtT) - r * K * er * norm.cdf(d2) + q * S * eq * norm.cdf(d1)
        rho = K * T * er * norm.cdf(d2)
    else:
        delta = eq * (norm.cdf(d1) - 1.0)
        theta = -(S * eq * pdf1 * sigma) / (2 * sqrtT) + r * K * er * norm.cdf(-d2) - q * S * eq * norm.cdf(-d1)
        rho = -K * T * er * norm.cdf(-d2)
    return {"delta": float(delta), "gamma": float(gamma), "vega": float(vega), "theta": float(theta), "rho": float(rho)}


def black76_price(F: float, K: float, T: float, r: float, sigma: float, opt: str = "call") -> float:
    return bsm_price(F, K, T, r, sigma, q=r, opt=opt)


def implied_vol(price: float, S: float, K: float, T: float, r: float, q: float = 0.0, opt: str = "call") -> float:
    intrinsic = max(S * np.exp(-q * T) - K * np.exp(-r * T), 0.0) if opt == "call" else max(K * np.exp(-r * T) - S * np.exp(-q * T), 0.0)
    if price <= intrinsic + 1e-6 or T <= 1e-6:
        return np.nan
    try:
        return float(brentq(lambda s: bsm_price(S, K, T, r, s, q, opt) - price, 1e-4, 4.0, maxiter=100))
    except Exception:
        return np.nan


def crr_binomial(S: float, K: float, T: float, r: float, sigma: float, N: int = 120, q: float = 0.0, opt: str = "put", american: bool = True) -> float:
    dt = T / N
    u = np.exp(sigma * np.sqrt(dt))
    d = 1.0 / u
    p = (np.exp((r - q) * dt) - d) / (u - d)
    disc = np.exp(-r * dt)
    j = np.arange(N + 1)
    ST = S * (u ** j) * (d ** (N - j))
    V = np.maximum(ST - K, 0.0) if opt == "call" else np.maximum(K - ST, 0.0)
    for i in range(N - 1, -1, -1):
        V = disc * (p * V[1:] + (1.0 - p) * V[:-1])
        if american:
            jj = np.arange(i + 1)
            Si = S * (u ** jj) * (d ** (i - jj))
            ex = np.maximum(Si - K, 0.0) if opt == "call" else np.maximum(K - Si, 0.0)
            V = np.maximum(V, ex)
    return float(V[0])


def sabr_iv(F: float, K: float, T: float, alpha: float, beta: float, rho: float, nu: float) -> float:
    """Hagan (2002) SABR implied volatility approximation."""
    if abs(F - K) < 1e-9:
        fk_b = F ** (1.0 - beta)
        term1 = ((1.0 - beta) ** 2 / 24.0) * (alpha ** 2) / (fk_b ** 2)
        term2 = 0.25 * rho * beta * nu * alpha / fk_b
        term3 = (2.0 - 3.0 * rho ** 2) * (nu ** 2) / 24.0
        return float((alpha / fk_b) * (1.0 + (term1 + term2 + term3) * T))
    log_fk = np.log(F / K)
    fk_mid = (F * K) ** ((1.0 - beta) / 2.0)
    z = (nu / alpha) * fk_mid * log_fk
    x_z = np.log((np.sqrt(1.0 - 2.0 * rho * z + z * z) + z - rho) / (1.0 - rho))
    denom = fk_mid * (1.0 + ((1.0 - beta) ** 2 / 24.0) * log_fk ** 2 + ((1.0 - beta) ** 4 / 1920.0) * log_fk ** 4)
    term1 = ((1.0 - beta) ** 2 / 24.0) * (alpha ** 2) / (fk_mid ** 2)
    term2 = 0.25 * rho * beta * nu * alpha / fk_mid
    term3 = (2.0 - 3.0 * rho ** 2) * (nu ** 2) / 24.0
    return float((alpha / denom) * (z / x_z) * (1.0 + (term1 + term2 + term3) * T))


def new_figure(figsize=(9.5, 4.8), nrows=1, ncols=1):
    fig, axes = plt.subplots(nrows, ncols, figsize=figsize, facecolor=BG)
    ax_list = np.atleast_1d(axes).ravel()
    for ax in ax_list:
        ax.set_facecolor(PANEL)
        ax.tick_params(colors=MUTED, labelsize=9)
        ax.xaxis.label.set_color(INK)
        ax.yaxis.label.set_color(INK)
        ax.title.set_color(INK)
        for spine in ax.spines.values():
            spine.set_color("#2a3242")
        ax.grid(True, color="#262f3f", alpha=0.55, linewidth=0.6)
    return fig, axes


def save_chart(fig, chapter_num: int) -> str:
    path = CHART_DIR / f"ch{chapter_num:02d}.png"
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=BG)
    plt.close(fig)
    return str(path)
