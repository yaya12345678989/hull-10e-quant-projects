"""Chapitre 32 — Modèles sans arbitrage : Arbre Trinomial Hull-White 1F calibré exactement à la courbe US + Obligation Callable."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from quant_core import load_treasury_curve, bootstrap_zero_curve, new_figure, save_chart, GOLD, BLUE, GREEN, CORAL, INK


def build_hull_white_tree(z_t, z_r, T=10.0, N=40, a=0.08, sigma=0.011):
    """Exact Hull-White (1994) trinomial tree matching every market discount factor P(0, t_i)."""
    dt = T / N
    dr = sigma * np.sqrt(3.0 * dt)
    j_max = int(np.ceil(0.184 / (a * dt)))
    # Step 1: Build symmetric tree for x(t) with zero initial value, find alpha(t_i) via Arrow-Debreu Q
    alphas = np.zeros(N)
    Q = {0: 1.0}
    tree_nodes = []

    for i in range(N):
        # Solve alpha_i so sum_j Q(i,j) * exp(-(alpha_i + j*dr)*dt) = P(0, (i+1)*dt)
        P_mkt = float(np.exp(-np.interp((i + 1) * dt, z_t, z_r) * (i + 1) * dt))
        s = sum(q_val * np.exp(-j * dr * dt) for j, q_val in Q.items())
        alpha_i = np.log(s / P_mkt) / dt
        alphas[i] = alpha_i
        tree_nodes.append((dict(Q), alpha_i))

        Q_next = {}
        for j, q_val in Q.items():
            r_ij = alpha_i + j * dr
            disc = np.exp(-r_ij * dt)
            aj = a * j * dt
            if j >= j_max:  # downward branching
                pu = 7.0 / 6.0 + 0.5 * (aj ** 2 - 3.0 * aj)
                pm = -1.0 / 3.0 - aj ** 2 + 2.0 * aj
                pd = 1.0 / 6.0 + 0.5 * (aj ** 2 - aj)
                shifts = [(j, pu), (j - 1, pm), (j - 2, pd)]
            elif j <= -j_max:  # upward branching
                pu = 1.0 / 6.0 + 0.5 * (aj ** 2 + aj)
                pm = -1.0 / 3.0 - aj ** 2 - 2.0 * aj
                pd = 7.0 / 6.0 + 0.5 * (aj ** 2 + 3.0 * aj)
                shifts = [(j + 2, pu), (j + 1, pm), (j, pd)]
            else:
                pu = 1.0 / 6.0 + 0.5 * (aj ** 2 - aj)
                pm = 2.0 / 3.0 - aj ** 2
                pd = 1.0 / 6.0 + 0.5 * (aj ** 2 + aj)
                shifts = [(j + 1, pu), (j, pm), (j - 1, pd)]
            for jn, p in shifts:
                Q_next[jn] = Q_next.get(jn, 0.0) + q_val * disc * p
        Q = Q_next

    return dt, dr, j_max, alphas, tree_nodes, Q


def price_bond_hw(dt, dr, j_max, alphas, tree_nodes, a, coupon=0.052, call_price=100.0, callable_after=3.0):
    N = len(alphas)
    # Terminal payoff at T = N*dt: 100 + semi-annual/quarterly coupon
    Q_last = tree_nodes[-1][0]
    all_j = range(-j_max - 2, j_max + 3)
    V_straight = {j: 100.0 + coupon * 100.0 * dt for j in all_j}
    V_call = dict(V_straight)

    for i in range(N - 1, -1, -1):
        alpha_i = alphas[i]
        t_i = i * dt
        Vs_new, Vc_new = {}, {}
        for j in tree_nodes[i][0].keys():
            r_ij = alpha_i + j * dr
            disc = np.exp(-r_ij * dt)
            aj = a * j * dt
            if j >= j_max:
                shifts = [(j, 7/6 + 0.5*(aj**2 - 3*aj)), (j-1, -1/3 - aj**2 + 2*aj), (j-2, 1/6 + 0.5*(aj**2 - aj))]
            elif j <= -j_max:
                shifts = [(j+2, 1/6 + 0.5*(aj**2 + aj)), (j+1, -1/3 - aj**2 - 2*aj), (j, 7/6 + 0.5*(aj**2 + 3*aj))]
            else:
                shifts = [(j+1, 1/6 + 0.5*(aj**2 - aj)), (j, 2/3 - aj**2), (j-1, 1/6 + 0.5*(aj**2 + aj))]
            cpn = coupon * 100.0 * dt if i > 0 else 0.0
            vs = disc * sum(p * V_straight.get(jn, 100.0) for jn, p in shifts) + cpn
            vc = disc * sum(p * V_call.get(jn, 100.0) for jn, p in shifts) + cpn
            if t_i >= callable_after:
                # Issuer exercises call option to cap bond value at call_price (+ accrued/cpn)
                vc = min(vc, call_price + cpn)
            Vs_new[j] = vs
            Vc_new[j] = vc
        V_straight, V_call = Vs_new, Vc_new
    return float(V_straight[0]), float(V_call[0])


def run():
    date_str, mats, par_y = load_treasury_curve()
    z_t, z_r, _ = bootstrap_zero_curve(mats, par_y)

    a, sig = 0.08, 0.0115
    dt, dr, j_max, alphas, tree_nodes, Q_end = build_hull_white_tree(z_t, z_r, T=10.0, N=40, a=a, sigma=sig)

    # Verify exact curve fit at T=10Y via Arrow-Debreu sum
    P10_tree = sum(Q_end.values())
    P10_mkt = float(np.exp(-np.interp(10.0, z_t, z_r) * 10.0))
    fit_err = abs(P10_tree - P10_mkt)

    # Price a 10Y NC3 (Non-Call 3Y) Callable Bond across coupons 4.5%..6.5%
    coupons = np.linspace(0.042, 0.065, 10)
    p_str, p_cal = [], []
    for c in coupons:
        vs, vc = price_bond_hw(dt, dr, j_max, alphas, tree_nodes, a, coupon=c, call_price=100.0, callable_after=3.0)
        p_str.append(vs)
        p_cal.append(vc)

    vs_55, vc_55 = price_bond_hw(dt, dr, j_max, alphas, tree_nodes, a, coupon=0.055, call_price=100.0, callable_after=3.0)
    opt_val = vs_55 - vc_55

    fig, (ax1, ax2) = new_figure(figsize=(9.6, 4.6), nrows=1, ncols=2)
    ax1.plot(np.arange(len(alphas)) * dt, alphas * 100, color=GOLD, lw=2.2, label="Drift calibré α(t) Hull-White")
    ax1.plot(mats[mats <= 10], par_y[mats <= 10] * 100, "o--", color=BLUE, ms=4, lw=1.4, label="Courbe US Treasury réelle")
    ax1.set_title("Calibration Exacte Hull-White 1F (10 ans)")
    ax1.set_xlabel("Temps t (années)")
    ax1.set_ylabel("Taux (%)")
    ax1.legend(frameon=False, labelcolor=INK, fontsize=8)

    ax2.plot(coupons * 100, p_str, "o-", color=BLUE, lw=1.8, label="Obligation Straight 10Y")
    ax2.plot(coupons * 100, p_cal, "s-", color=GOLD, lw=2.2, label="Obligation Callable 10Y NC3")
    ax2.fill_between(coupons * 100, p_cal, p_str, color=CORAL, alpha=0.18, label="Option de remboursement (Call)")
    ax2.set_title("Convexité Négative d'une Obligation Callable")
    ax2.set_xlabel("Coupon (%)")
    ax2.set_ylabel("Prix (% du pair)")
    ax2.legend(frameon=False, labelcolor=INK, fontsize=7.8)
    chart = save_chart(fig, 32)

    return {
        "chapter": 32,
        "title_fr": "Taux Court Sans Arbitrage : Arbre Trinomial Hull-White 1F & Obligation Callable 10Y NC3",
        "title_en": "No-Arbitrage Short-Rate: Exact Hull-White 1F Trinomial Tree & 10Y NC3 Callable Bond",
        "data_date": date_str,
        "source": "U.S. Dept. of the Treasury Daily Par Yield Curve",
        "metrics": {
            "Erreur fit courbe P(0, 10Y)": f"{fit_err:.2e} (calibrage exact)",
            "Obligation 10Y 5,50% Straight": f"{vs_55:.2f}%",
            "Obligation 10Y NC3 Callable": f"{vc_55:.2f}%",
            "Valeur Call Bermudien intégré": f"{opt_val:.2f}% du pair ({opt_val/7.5*100:.0f} pb/an)",
        },
        "takeaway_fr": "L'arbre Hull-White reproduit la courbe zéro-coupon au centième de pb près et capture exactement la convexité négative des obligations callable vendues en DCM/Structuration.",
        "chart": chart,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False))
