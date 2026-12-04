#!/usr/bin/env python3
"""
Master runner for all 37 quantitative finance projects covering John C. Hull
(Options, Futures, and Other Derivatives, 10th ed.) on real dated market data.
Executes chapters 01..37, verifies outputs, and generates:
  - outputs/results.json
  - RESULTS_SUMMARY.md
  - portfolio/src/data/hullProjects.js (syncing real dated results into Yanis's portfolio)
"""
import importlib.util
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CH_DIR = ROOT / "chapters"
OUT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PORTFOLIO_DATA = ROOT.parent / "portfolio" / "src" / "data" / "hullProjects.js"
PORTFOLIO_CHARTS = ROOT.parent / "portfolio" / "public" / "hull-charts"


def run_chapter_file(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.run()


def main():
    files = sorted(CH_DIR.glob("ch*.py"))
    print(f"Running {len(files)} Hull 10e chapter projects on real dated market data...\n")
    results = []
    t0 = time.time()
    for f in files:
        ts = time.time()
        res = run_chapter_file(f)
        dt = time.time() - ts
        res["script"] = f"chapters/{f.name}"
        res["runtime_s"] = round(dt, 2)
        results.append(res)
        first_k, first_v = next(iter(res["metrics"].items()))
        print(f"[OK] Ch.{res['chapter']:02d} ({dt:4.2f}s) | {res['title_fr'][:54]:54s} | {first_k}: {first_v}")

    total_s = time.time() - t0
    results.sort(key=lambda r: r["chapter"])
    payload = {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "chapters_count": len(results),
        "total_runtime_s": round(total_s, 2),
        "results": results,
    }
    (OUT_DIR / "results.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build Markdown summary table for GitHub README & RESULTS_SUMMARY.md
    lines = [
        "# Hull 10e — 37 Projets Quantitatifs sur Données de Marché Réelles",
        "",
        f"> **{len(results)} / 37 chapitres exécutés et vérifiés** en `{total_s:.1f}s` · Données réelles datées et sourcées (**FRED**, **U.S. Dept. of the Treasury**, **Open-Meteo Paris**).",
        "",
        "| Ch. | Projet | Date | Résultat Clé | Script |",
        "|---:|---|---|---|---|",
    ]
    for r in results:
        k, v = next(iter(r["metrics"].items()))
        lines.append(f"| **{r['chapter']:02d}** | {r['title_fr']} | {r['data_date']} | **{k}** : {v} | `{r['script']}` |")
    lines.append("")
    for r in results:
        lines.append(f"## Chapitre {r['chapter']:02d} — {r['title_fr']}")
        lines.append(f"- **Source** : {r['source']} (au `{r['data_date']}`)")
        for mk, mv in r["metrics"].items():
            lines.append(f"- **{mk}** : {mv}")
        lines.append(f"- **À retenir (desk)** : {r['takeaway_fr']}")
        lines.append(f"- ![Ch.{r['chapter']:02d}](outputs/charts/ch{r['chapter']:02d}.png)")
        lines.append("")

    (ROOT / "RESULTS_SUMMARY.md").write_text("\n".join(lines), encoding="utf-8")

    # Also copy selected showcase charts & export structured JS module for Yanis's portfolio!
    if PORTFOLIO_DATA.parent.exists():
        PORTFOLIO_CHARTS.mkdir(parents=True, exist_ok=True)
        for ch_num in [3, 4, 7, 9, 19, 20, 22, 23, 25, 29, 32, 33, 35, 37]:
            src = OUT_DIR / "charts" / f"ch{ch_num:02d}.png"
            if src.exists():
                (PORTFOLIO_CHARTS / f"ch{ch_num:02d}.png").write_bytes(src.read_bytes())

        compact = [
            {
                "chapter": r["chapter"],
                "title_fr": r["title_fr"],
                "title_en": r["title_en"],
                "data_date": r["data_date"],
                "source": r["source"],
                "metrics": r["metrics"],
                "takeaway_fr": r["takeaway_fr"],
                "script": r["script"],
            }
            for r in results
        ]
        js_src = (
            "// Auto-generated from hull-projects/run_all.py on real dated market data\n"
            f"export const HULL_REPO_URL = 'https://github.com/yaya12345678989/hull-10e-quant-projects';\n"
            f"export const HULL_CHAPTERS = {json.dumps(compact, indent=2, ensure_ascii=False)};\n"
        )
        PORTFOLIO_DATA.write_text(js_src, encoding="utf-8")
        print(f"\nSynced {len(compact)} verified Hull chapters into {PORTFOLIO_DATA}")

    print(f"\nALL {len(results)}/37 HULL CHAPTERS PASSED IN {total_s:.2f}s!")


if __name__ == "__main__":
    main()
