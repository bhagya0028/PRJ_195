"""Runs all scenarios + sensitivity studies, saves tables and figures."""
import numpy as np, pandas as pd, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from dataclasses import replace
import desal_model as dm

OUT = "results"
import os; os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
COL = {"RO": "#1f6fb2", "PVRO": "#e59a1a", "ED": "#3a9a5b", "LTTD": "#7b4fa3", "STILL": "#888888"}
LAB = {"RO": "RO", "PVRO": "PV-RO", "ED": "ED", "LTTD": "LTTD", "STILL": "Solar still"}

# ---------- 1. scenario table
tables, summary = [], {}
for s in dm.SCENARIOS:
    r = dm.rank(dm.evaluate(s)); r.insert(0, "scenario", s.name); tables.append(r)
    r_cost = dm.rank(dm.evaluate(s), dict(cost=1, energy=0, om=0, co2=0))
    summary[s.name] = dict(default=list(r[r.feasible].tech), cost_only=list(r_cost[r_cost.feasible].tech))
full = pd.concat(tables); full.to_csv(f"{OUT}/scenario_results.csv", index=False)
print(json.dumps(summary, indent=1))

# ---------- Fig A: architecture
fig, ax = plt.subplots(figsize=(7.2, 2.6)); ax.axis("off")
boxes = [("Input\nTDS, pH, temp,\ndemand, site", "#dbe9f6"), ("Validation &\npre-processing\nrange checks", "#dff0e4"),
         ("Technology\nscreening\nfeasibility filters", "#fbeed3"), ("Performance &\ncost model\nSEC, LCOW, CO$_2$", "#e6dff0"),
         ("Ranking &\ndashboard\nStreamlit", "#f6dede")]
for i, (t, c) in enumerate(boxes):
    x = i * 1.45
    ax.add_patch(plt.Rectangle((x, 0.2), 1.2, 1.0, fc=c, ec="#444", lw=0.8, zorder=2))
    ax.text(x + 0.6, 0.7, t, ha="center", va="center", fontsize=7.4, zorder=3)
    if i < 4: ax.annotate("", xy=(x + 1.43, 0.7), xytext=(x + 1.22, 0.7), arrowprops=dict(arrowstyle="->", lw=1))
ax.set_xlim(-0.1, 7.1); ax.set_ylim(0, 1.4)
plt.savefig(f"{OUT}/fig_architecture.png", dpi=220, bbox_inches="tight"); plt.close()

# ---------- Fig B: SEC vs feed TDS (inland range)
tds = np.arange(500, 14001, 250)
sec_ro = [dm.ro_design(dm.Site(tds=t, demand=20, site_type="inland", power="grid", temp=27))["sec"] for t in tds]
sec_ed = [0.25 + 0.22 * (t / 1000 * 0.92) if t <= 10000 else np.nan for t in tds]
fig, ax = plt.subplots(figsize=(3.4, 2.5))
ax.plot(tds / 1000, sec_ro, color=COL["RO"], label="RO")
ax.plot(tds / 1000, sec_ed, color=COL["ED"], label="ED")
ax.axvline(0.5 / 0.08, color="#999", ls=":", lw=1); ax.text(0.5 / 0.08 + 0.15, 0.25, "ED product\n> 500 mg/L", fontsize=6.5, color="#666")
ax.set_xlabel("Feed TDS (g/L)"); ax.set_ylabel("Specific energy (kWh/m$^3$)"); ax.legend(frameon=False)
plt.savefig(f"{OUT}/fig_sec_vs_tds.png", dpi=220, bbox_inches="tight"); plt.close()

# ---------- Fig C: LCOW per scenario
fig, ax = plt.subplots(figsize=(7.2, 2.9))
names = [s.name.split(" ", 1)[0] for s in dm.SCENARIOS]
w = 0.16
for j, t in enumerate(["RO", "PVRO", "ED", "LTTD", "STILL"]):
    vals = []
    for s in dm.SCENARIOS:
        r = dm.evaluate(s); r = r[r.tech == t].iloc[0]
        vals.append(r.lcow if r.feasible else np.nan)
    ax.bar(np.arange(len(names)) + (j - 2) * w, vals, w, color=COL[t], label=LAB[t])
ax.set_xticks(range(len(names))); ax.set_xticklabels(names)
ax.set_ylabel("Cost of water (INR/m$^3$)"); ax.set_yscale("log"); ax.legend(ncol=5, frameon=False, fontsize=7.5, loc="upper right")
ax.set_ylim(30, 3000)
plt.savefig(f"{OUT}/fig_lcow_scenarios.png", dpi=220, bbox_inches="tight"); plt.close()

# ---------- Fig D: island tariff sensitivity (S1)
tar = np.arange(4, 41, 1.0)
res = {t: [] for t in ["RO", "PVRO", "LTTD"]}
for x in tar:
    r = dm.evaluate(replace(dm.SCENARIOS[0], tariff=x)).set_index("tech")
    for t in res: res[t].append(r.loc[t, "lcow"])
fig, ax = plt.subplots(figsize=(3.4, 2.5))
for t in res: ax.plot(tar, res[t], color=COL[t], label=LAB[t])
ax.set_xlabel("Electricity cost (INR/kWh)"); ax.set_ylabel("Cost of water (INR/m$^3$)"); ax.legend(frameon=False)
plt.savefig(f"{OUT}/fig_tariff_sensitivity.png", dpi=220, bbox_inches="tight"); plt.close()
cross_pv = tar[np.argmax(np.array(res["PVRO"]) < np.array(res["RO"]))]
cross_lttd = tar[np.argmax(np.array(res["LTTD"]) < np.array(res["RO"]))] if (np.array(res["LTTD"]) < np.array(res["RO"])).any() else None

# ---------- LTTD break-even capex in S1
base_capex = dm.CAPEX_100["LTTD"]
be = None
for f in np.arange(1.0, 0.05, -0.01):
    dm.CAPEX_100["LTTD"] = base_capex * f
    r = dm.evaluate(dm.SCENARIOS[0]).set_index("tech")
    if r.loc["LTTD", "lcow"] <= r.loc["RO", "lcow"]:
        be = f; break
dm.CAPEX_100["LTTD"] = base_capex

# ---------- ED vs RO cost over TDS (S3-like, cost-only) 
tds2 = np.arange(1000, 10001, 250); ro_c, ed_c = [], []
for t in tds2:
    r = dm.evaluate(dm.Site(tds=t, demand=20, site_type="inland", power="grid", temp=27)).set_index("tech")
    ro_c.append(r.loc["RO", "lcow"]); ed_c.append(r.loc["ED", "lcow"])
cross_ed = None
for a, b, t in zip(ro_c, ed_c, tds2):
    if a < b: continue
    cross_ed = t; break

facts = dict(cross_pv_tariff=float(cross_pv), cross_lttd_tariff=None if cross_lttd is None else float(cross_lttd),
             lttd_breakeven_capex_factor=be, ed_cheaper_than_ro_from=cross_ed,
             ro_c_first=ro_c[0], ed_c_first=ed_c[0])
json.dump(dict(summary=summary, facts=facts), open(f"{OUT}/facts.json", "w"), indent=1, default=float)
print(facts)
