# -*- coding: utf-8 -*-
"""博罗决策风洞 试跑 W-01：1000万元扩产线 5 年 NPV 蒙特卡洛（演示级，D 级假设）"""
import json, os, sys, hashlib, datetime
import numpy as np
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "params.json"), encoding="utf-8"))
N = 20000
SEED = 20261229
I0 = float(P["capex_wan"])
RAMP = np.array(P["ramp"], dtype=float)
H = P["horizon_years"]
TAX = P["tax_rate"]
DEP = I0 / P["depreciation_years"]

ORDER = ["k", "m", "U", "delta", "f", "wc", "r", "resid"]


def draw(overrides=None):
    rng = np.random.default_rng(SEED)
    out = {}
    for name in ORDER:
        if overrides and name in overrides:
            out[name] = np.full(N, float(overrides[name]))
            continue
        p = P["params"][name]
        out[name] = rng.triangular(p["low"], p["mode"], p["high"], size=N)
    return out


def simulate(d):
    k, m, U, delta = d["k"], d["m"], d["U"], d["delta"]
    f, wc, r, resid = d["f"], d["wc"], d["r"], d["resid"]
    years = np.arange(1, H + 1)
    decay = (1.0 - delta)[:, None] ** (years - 1)[None, :]
    rev = I0 * (k * U)[:, None] * RAMP[None, :] * decay
    contrib = rev * m[:, None]
    fixed = I0 * f[:, None]
    profit = contrib - fixed - DEP
    tax = np.maximum(profit, 0.0) * TAX
    cf = contrib - fixed - tax
    wc_stock = rev * wc[:, None]
    dwc = np.diff(np.concatenate([np.zeros((N, 1)), wc_stock], axis=1), axis=1)
    df = 1.0 / ((1.0 + r)[:, None] ** years[None, :])
    pv_flows = np.sum((cf - dwc) * df, axis=1)
    tail = (wc_stock[:, -1] + I0 * resid) * df[:, -1]
    npv = -I0 + pv_flows + tail
    npv_no_resid = -I0 + pv_flows + wc_stock[:, -1] * df[:, -1]
    cum = -I0 + np.cumsum(cf - dwc, axis=1)
    return {"npv": npv, "npv_no_resid": npv_no_resid, "min_cum": cum.min(axis=1)}


def pct(a, q):
    return float(np.percentile(a, q))


def summarize(res):
    npv = res["npv"]
    counts, edges = np.histogram(npv, bins=48)
    hist = {"centers": [round(float((edges[i] + edges[i + 1]) / 2), 1) for i in range(len(counts))],
            "counts": [int(c) for c in counts]}
    d = draw()
    corr = {}
    for name in ORDER:
        rho, _ = spearmanr(d[name], npv)
        corr[name] = round(float(rho), 3)
    # 龙卷风：单参数低/高固定（其余保持同一种子抽样 → CRN）
    tnames = ["k", "m", "U", "delta", "f", "r", "resid"]
    tornado = []
    for name in tnames:
        p = P["params"][name]
        plo = float(np.mean(simulate(draw({name: p["low"]}))["npv"] > 0))
        phi = float(np.mean(simulate(draw({name: p["high"]}))["npv"] > 0))
        tornado.append({"name": name, "low": p["low"], "high": p["high"],
                        "p_low": round(plo, 4), "p_high": round(phi, 4),
                        "delta_pp": round((phi - plo) * 100, 1)})
    tornado.sort(key=lambda x: abs(x["delta_pp"]), reverse=True)
    m = {
        "p_npv_positive": round(float(np.mean(npv > 0)), 4),
        "p_npv_positive_no_resid": round(float(np.mean(res["npv_no_resid"] > 0)), 4),
        "npv_mean": round(float(np.mean(npv)), 1),
        "npv_p10": round(pct(npv, 10), 1),
        "npv_p50": round(pct(npv, 50), 1),
        "npv_p90": round(pct(npv, 90), 1),
        "p_cum_cash_negative": round(float(np.mean(res["min_cum"] < 0)), 4),
        "p5_cum_cash": round(pct(res["min_cum"], 5), 1),
        "corr": corr,
        "tornado": tornado,
        "hist": hist,
        "loss_p50_if_negative": round(pct(npv[npv <= 0], 50), 1) if np.any(npv <= 0) else 0.0,
    }
    return m


def main():
    d = draw()
    res = simulate(d)
    metrics = summarize(res)
    out = {"meta": {"case": P["case"], "data_grade": P["data_grade"], "note": P["note"],
                    "n_paths": N, "seed": SEED, "horizon_years": H, "capex_wan": I0,
                    "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                    "currency_unit": "万元"},
           "metrics": metrics}
    rp = os.path.join(HERE, "results.json")
    with open(rp, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(rp, "rb").read()).hexdigest()[:16]
    manifest = {"run_id": "W-01-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S"),
                "python": sys.version.split()[0], "numpy": np.__version__,
                "results_sha256_16": sha, "seed": SEED, "n_paths": N,
                "script": os.path.basename(__file__),
                "script_sha256_16": hashlib.sha256(open(__file__, "rb").read()).hexdigest()[:16],
                "resolved_at": out["meta"]["generated_at"]}
    json.dump(manifest, open(os.path.join(HERE, "run_manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    m = metrics
    print("P(NPV>0)=%.1f%%  P(不含残值)=%.1f%%  NPV P10/P50/P90=%.0f / %.0f / %.0f 万元" % (
        m["p_npv_positive"] * 100, m["p_npv_positive_no_resid"] * 100, m["npv_p10"], m["npv_p50"], m["npv_p90"]))
    print("首年/累计现金为负概率=%.1f%%  最敏感=%s(%+.1fpp)" % (
        m["p_cum_cash_negative"] * 100, m["tornado"][0]["name"], m["tornado"][0]["delta_pp"]))
    print("sha16", sha)


if __name__ == "__main__":
    main()