#!/usr/bin/env python3
"""
Fetch 100% real, dated, open-access market data from:
  - Stooq (daily historical OHLCV for indices, equities, FX, commodities, ETFs)
  - FRED (Federal Reserve Bank of St. Louis: SOFR, Fed Funds, Treasury yields, ICE BofA IG/HY/BBB OAS credit spreads, VIX, WTI, Brent, FX, S&P 500, NASDAQ)
  - U.S. Department of the Treasury (full daily par yield curve 1M-30Y)
  - Open-Meteo Historical Archive (Paris daily mean/min/max temperatures for Weather Derivatives)
  - CBOE Delayed Option Chain / Nasdaq API (real live listed SPY/AAPL option quotes)
"""
import io
import json
import time
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
HIST_DIR = DATA_DIR / "history"
OPT_DIR = DATA_DIR / "options"
HIST_DIR.mkdir(parents=True, exist_ok=True)
OPT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}

STOOQ_TICKERS = {
    "SP500": "^spx",
    "CAC40": "^cac",
    "DAX": "^dax",
    "AAPL": "aapl.us",
    "MSFT": "msft.us",
    "BNP": "bnp.fr",
    "DAL": "dal.us",
    "XLE": "xle.us",
    "TLT": "tlt.us",
    "IEF": "ief.us",
    "LQD": "lqd.us",
    "HYG": "hyg.us",
    "SPY": "spy.us",
    "EURUSD": "eurusd",
    "GBPUSD": "gbpusd",
    "USDJPY": "usdjpy",
    "GOLD": "xauusd",
    "WTI": "cl.f",
    "BRENT": "cb.f",
    "NATGAS": "ng.f",
    "COPPER": "hg.f",
}

FRED_SERIES = {
    "SOFR": "SOFR",
    "DFF": "DFF",
    "DGS1MO": "DGS1MO",
    "DGS3MO": "DGS3MO",
    "DGS6MO": "DGS6MO",
    "DGS1": "DGS1",
    "DGS2": "DGS2",
    "DGS5": "DGS5",
    "DGS10": "DGS10",
    "DGS30": "DGS30",
    "IG_OAS": "BAMLC0A0CM",
    "HY_OAS": "BAMLH0A0HYM2",
    "BBB_OAS": "BAMLC0A4CBBB",
    "VIX": "VIXCLS",
    "WTI_SPOT": "DCOILWTICO",
    "BRENT_SPOT": "DCOILBRENTEU",
    "NATGAS_SPOT": "DHHNGSP",
    "EURUSD_FRED": "DEXUSEU",
    "GBPUSD_FRED": "DEXUSUK",
    "USDJPY_FRED": "DEXJPUS",
    "SP500_FRED": "SP500",
    "ECB_ESTR": "ECBESTRVOLWGTTRMDMNRT",
}


def fetch_stooq(name: str, sym: str):
    url = f"https://stooq.com/q/d/l/?s={sym}&i=d"
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    txt = r.text.strip()
    if "Date,Open" not in txt[:80] or len(txt.splitlines()) < 30:
        raise ValueError(f"Invalid Stooq CSV ({txt[:60]!r})")
    df = pd.read_csv(io.StringIO(txt), parse_dates=["Date"]).set_index("Date").sort_index()
    df = df.loc["2020-01-01":].dropna(subset=["Close"])
    df.to_csv(HIST_DIR / f"{name}.csv")
    return {
        "ticker": sym,
        "source": "Stooq Daily Historical",
        "rows": int(len(df)),
        "start": str(df.index[0])[:10],
        "end": str(df.index[-1])[:10],
        "last_close": round(float(df["Close"].iloc[-1]), 6),
    }


def fetch_fred(name: str, sid: str):
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    df.columns = ["Date", "Close"]
    df["Date"] = pd.to_datetime(df["Date"])
    df["Close"] = pd.to_numeric(df["Close"], errors="coerce")
    df = df.dropna().set_index("Date").sort_index()
    df = df.loc["2020-01-01":]
    df.to_csv(HIST_DIR / f"FRED_{name}.csv")
    return {
        "series": sid,
        "source": "FRED (Federal Reserve Bank of St. Louis)",
        "rows": int(len(df)),
        "start": str(df.index[0])[:10],
        "end": str(df.index[-1])[:10],
        "last_value": round(float(df["Close"].iloc[-1]), 6),
    }


def fetch_cboe_options(sym: str):
    """Fetch real live listed option quotes from CBOE delayed quotes JSON API."""
    url = f"https://cdn.cboe.com/api/global/delayed_quotes/options/{sym}.json"
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    payload = r.json()["data"]
    spot = float(payload["current_price"])
    rows = []
    for opt in payload["options"]:
        # Symbol format e.g. SPY261218C00600000
        code = opt["option"]
        # Parse expiry and type from OCC symbol
        tail = code[len(sym):]
        if len(tail) < 15:
            continue
        yy, mm, dd = tail[0:2], tail[2:4], tail[4:6]
        kind = "call" if tail[6] == "C" else "put"
        strike = int(tail[7:15]) / 1000.0
        exp = f"20{yy}-{mm}-{dd}"
        bid = float(opt.get("bid") or 0.0)
        ask = float(opt.get("ask") or 0.0)
        last = float(opt.get("last_trade_price") or 0.0)
        iv = float(opt.get("iv") or 0.0)
        if strike <= 0 or (bid <= 0 and ask <= 0 and last <= 0):
            continue
        rows.append(
            {
                "expiry": exp,
                "type": kind,
                "strike": strike,
                "bid": bid,
                "ask": ask,
                "lastPrice": last,
                "volume": int(opt.get("volume") or 0),
                "openInterest": int(opt.get("open_interest") or 0),
                "impliedVolatility": iv,
                "delta": opt.get("delta"),
                "gamma": opt.get("gamma"),
                "vega": opt.get("vega"),
                "theta": opt.get("theta"),
            }
        )
    df = pd.DataFrame(rows)
    # Keep 5 clean well-spaced expiries (30d..365d) near spot +/- 35%
    today = datetime.now(timezone.utc).date()
    exps = sorted(df["expiry"].unique())
    selected = []
    for td in [25, 60, 120, 210, 340]:
        valid = [e for e in exps if (datetime.strptime(e, "%Y-%m-%d").date() - today).days >= 10]
        if valid:
            best = min(valid, key=lambda e: abs((datetime.strptime(e, "%Y-%m-%d").date() - today).days - td))
            if best not in selected:
                selected.append(best)
    sub = df[df["expiry"].isin(selected) & (df["strike"] >= spot * 0.65) & (df["strike"] <= spot * 1.35)].copy()
    sub.to_csv(OPT_DIR / f"{sym}_options.csv", index=False)
    return {
        "source": "CBOE Delayed Quotes API",
        "spot": round(spot, 4),
        "timestamp": payload.get("timestamp"),
        "expiries": selected,
        "contracts": int(len(sub)),
    }


def fetch_treasury_curve():
    for y in [datetime.now().year, datetime.now().year - 1, 2025]:
        url = (
            f"https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
            f"daily-treasury-rates.csv/{y}/all?type=daily_treasury_yield_curve&field_tdr_date_value={y}&page&_format=csv"
        )
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code == 200 and "Date" in r.text[:120]:
                out = DATA_DIR / "us_treasury_curve.csv"
                out.write_text(r.text, encoding="utf-8")
                df = pd.read_csv(out)
                if not df.empty:
                    latest = {k: (None if pd.isna(v) else v) for k, v in df.iloc[0].to_dict().items()}
                    print(f"[OK] US Treasury ({y}): {len(df)} rows, latest={latest.get('Date')}")
                    return {"source": url, "rows": int(len(df)), "latest": latest}
        except Exception as exc:
            print(f"[WARN] Treasury {y}: {exc}")
    return None


def fetch_paris_weather():
    url = (
        "https://archive-api.open-meteo.com/v1/archive"
        "?latitude=48.8566&longitude=2.3522"
        "&start_date=2021-01-01&end_date=2025-12-31"
        "&daily=temperature_2m_mean,temperature_2m_max,temperature_2m_min"
        "&timezone=Europe/Paris"
    )
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    df = pd.DataFrame(r.json()["daily"])
    df.to_csv(DATA_DIR / "paris_weather.csv", index=False)
    print(f"[OK] Paris weather (Open-Meteo): {len(df)} rows")
    return {"source": "Open-Meteo Historical Archive (Paris 48.86N, 2.35E)", "rows": int(len(df))}


def main():
    hist_meta = {}
    for name, sym in STOOQ_TICKERS.items():
        try:
            hist_meta[name] = fetch_stooq(name, sym)
            print(f"[OK] Stooq {name:8s} ({sym:8s}): {hist_meta[name]['rows']:4d} rows, {hist_meta[name]['end']} = {hist_meta[name]['last_close']:.4f}")
        except Exception as exc:
            print(f"[WARN] Stooq {name} ({sym}): {exc}")
        time.sleep(0.1)

    fred_meta = {}
    for name, sid in FRED_SERIES.items():
        try:
            fred_meta[name] = fetch_fred(name, sid)
            print(f"[OK] FRED  {name:11s} ({sid:12s}): {fred_meta[name]['rows']:4d} rows, {fred_meta[name]['end']} = {fred_meta[name]['last_value']:.4f}")
        except Exception as exc:
            print(f"[WARN] FRED  {name} ({sid}): {exc}")

    opt_meta = {}
    for sym in ["SPY", "AAPL"]:
        try:
            opt_meta[sym] = fetch_cboe_options(sym)
            print(f"[OK] CBOE  {sym:6s}: spot={opt_meta[sym]['spot']}, contracts={opt_meta[sym]['contracts']}, exp={opt_meta[sym]['expiries']}")
        except Exception as exc:
            print(f"[WARN] CBOE  {sym}: {exc}")

    treasury = fetch_treasury_curve()
    weather = fetch_paris_weather()

    summary = {
        "fetched_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "histories": hist_meta,
        "fred": fred_meta,
        "options": opt_meta,
        "us_treasury": treasury,
        "paris_weather": weather,
    }
    (DATA_DIR / "metadata.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nALL DONE! Stooq={len(hist_meta)}, FRED={len(fred_meta)}, CBOE options={len(opt_meta)}")


if __name__ == "__main__":
    main()
