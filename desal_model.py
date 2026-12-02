"""
desal_model.py
Simplified engineering model for screening low-cost desalination options
for Lakshadweep (seawater, island) and inland saline groundwater sites.

PRJ_195 - CSE7102 Mini Project, Presidency University.

IMPORTANT: this is a screening / decision-support model. The parameter values
below are assumptions chosen from ranges commonly reported in the desalination
literature. They are NOT measurements and should be recalibrated with local
quotations and plant data before any real investment decision.
"""
from dataclasses import dataclass
import math
import pandas as pd

# ---------------------------------------------------------------- inputs
@dataclass
class Site:
    name: str = "Site"
    tds: float = 35000.0        # feed TDS, mg/L
    ph: float = 8.0
    temp: float = 28.0          # feed temperature, deg C
    demand: float = 100.0       # required potable water, m3/day
    site_type: str = "island"   # "island" (deep cold water nearby) or "inland"
    power: str = "diesel"       # "grid", "diesel" or "none"
    tariff: float = None        # INR/kWh; defaults set below
    psh: float = 5.5            # peak sun hours (kWh/m2/day)
    land_m2: float = 1000.0     # land available for solar equipment

DEFAULT_TARIFF = {"grid": 7.0, "diesel": 20.0, "none": 0.0}
EMISSION_FACTOR = {"grid": 0.71, "diesel": 0.90, "none": 0.0}  # kg CO2/kWh (approx.)

BIS_ACCEPTABLE_TDS = 500.0   # mg/L, IS 10500:2012
DISCOUNT = 0.08
OP_DAYS = 330

def crf(i, n):
    return i * (1 + i) ** n / ((1 + i) ** n - 1)

def osmotic_pressure_bar(tds_mgL):
    # ~0.77 bar per g/L, gives ~27 bar for 35 g/L seawater
    return 0.00077 * tds_mgL

# ------------------------------------------------- technology parameters
# capex_100: INR per (m3/day) of capacity at a 100 m3/day plant (assumed)
CAPEX_100 = {"RO_SW": 1.6e5, "RO_BW": 0.7e5, "ED": 1.1e5, "LTTD": 4.0e5}
LIFE = {"RO": 15, "PVRO": 15, "ED": 15, "LTTD": 20, "STILL": 8}
OM_FRAC = {"RO": 0.04, "PVRO": 0.04, "ED": 0.04, "LTTD": 0.03, "STILL": 0.02}   # of capex per year
CONSUMABLES = {"RO": 6.0, "PVRO": 6.0, "ED": 5.0, "LTTD": 2.0, "STILL": 0.0}    # INR/m3
COMPLEXITY = {"RO": 3.0, "PVRO": 3.5, "ED": 3.0, "LTTD": 4.0, "STILL": 1.0}      # 1 simple .. 5 complex
PV_CAPEX_KWP = 55000.0       # INR per kWp installed
PV_PR = 0.75                 # performance ratio
PV_M2_PER_KWP = 6.5
TANK_INR_PER_M3 = 10000.0
STILL_CAPEX_M2 = 4500.0
STILL_PROD_LM2 = 3.0         # L/m2/day at 5.5 PSH
LTTD_SEC = 4.0               # kWh/m3, assumed (pumping + vacuum)

NAMES = {"RO": "Reverse osmosis (grid/diesel)", "PVRO": "Solar PV-powered RO",
         "ED": "Electrodialysis", "LTTD": "Low temp. thermal (LTTD)",
         "STILL": "Basin solar still"}

MIN_CAPEX = 20000.0   # INR, floor for very small membrane units (pump, housing, controls)

def economies_of_scale(base, demand):
    """total capex for a plant of given capacity, exponent 0.8 around 100 m3/day"""
    return max(MIN_CAPEX, base * 100.0 * (demand / 100.0) ** 0.8)

def ro_design(site):
    """returns dict with pressure, recovery, sec, rejection, kind"""
    tds, T, Q = site.tds, site.temp, site.demand
    seawater = tds >= 15000
    if seawater:
        r, dp, aux, rej = 0.42, 8.0, 0.6, 0.995
        erd = 0.0 if Q < 50 else (0.6 if Q < 200 else 0.9)
    else:
        r = min(0.8, max(0.5, 0.80 - 0.00002 * tds))
        dp, aux, rej, erd = 5.0, 0.3, 0.985, 0.0
    pi_c = osmotic_pressure_bar(tds) / (1 - r)
    P = pi_c + dp
    fT = min(1.15, max(0.85, 1 - 0.008 * (T - 25)))
    eta = 0.75
    hyd = 0.02778 * P * fT / eta * (1 / r - erd * (1 - r) / r)
    return dict(seawater=seawater, r=r, P=P, sec=hyd + aux, rej=rej)

def _money(capex, demand, tech, sec, tariff, extra_om=0.0):
    ann = demand * OP_DAYS
    cap_cost = capex * crf(DISCOUNT, LIFE[tech]) + capex * OM_FRAC[tech] + extra_om
    return cap_cost / ann + sec * tariff + CONSUMABLES[tech]

def evaluate(site):
    """Return a DataFrame with one row per technology for the given site."""
    tariff = site.tariff if site.tariff is not None else DEFAULT_TARIFF[site.power]
    reliable = site.power in ("grid", "diesel")
    ef = EMISSION_FACTOR[site.power]
    rows = []
    Q = site.demand

    # ---- RO
    d = ro_design(site)
    base = CAPEX_100["RO_SW"] if d["seawater"] else CAPEX_100["RO_BW"]
    capex_ro = economies_of_scale(base, Q)
    ok, why = True, ""
    if not reliable:
        ok, why = False, "needs reliable power"
    prod = site.tds * (1 - d["rej"])
    rows.append(dict(tech="RO", feasible=ok, reason=why, product_tds=prod, sec=d["sec"],
                     lcow=_money(capex_ro, Q, "RO", d["sec"], tariff),
                     co2=d["sec"] * ef, land=0.0, recovery=d["r"], complexity=COMPLEXITY["RO"]))

    # ---- PV-RO (no batteries, water storage instead)
    psh = site.psh
    ok, why = True, ""
    if psh < 4.0:
        ok, why = False, "solar resource too low"
    hours = min(24.0, 1.5 * psh)
    oversize = 24.0 / hours
    kwp = d["sec"] * Q / (psh * PV_PR)
    capex_pv = (capex_ro * (1 + 0.5 * (oversize - 1)) + kwp * PV_CAPEX_KWP + Q * TANK_INR_PER_M3)
    land = kwp * PV_M2_PER_KWP
    if land > site.land_m2:
        ok, why = False, "not enough land for PV"
    rows.append(dict(tech="PVRO", feasible=ok, reason=why, product_tds=prod, sec=d["sec"],
                     lcow=_money(capex_pv, Q, "PVRO", d["sec"], 0.0),
                     co2=0.0, land=land, recovery=d["r"], complexity=COMPLEXITY["PVRO"]))

    # ---- Electrodialysis
    ok, why = True, ""
    if not reliable:
        ok, why = False, "needs reliable power"
    elif site.tds > 10000:
        ok, why = False, "feed too saline for ED"
    elif site.tds < 500:
        ok, why = False, "no desalination needed"
    removal = 0.92
    sec_ed = 0.25 + 0.22 * (site.tds / 1000.0 * removal)
    prod_ed = site.tds * (1 - removal)
    rows.append(dict(tech="ED", feasible=ok, reason=why, product_tds=prod_ed, sec=sec_ed,
                     lcow=_money(economies_of_scale(CAPEX_100["ED"], Q), Q, "ED", sec_ed, tariff),
                     co2=sec_ed * ef, land=0.0, recovery=0.8, complexity=COMPLEXITY["ED"]))

    # ---- LTTD
    ok, why = True, ""
    if site.site_type != "island":
        ok, why = False, "needs deep cold seawater"
    elif site.tds < 30000:
        ok, why = False, "designed for seawater"
    elif Q < 50:
        ok, why = False, "not viable below ~50 m3/day"
    elif not reliable:
        ok, why = False, "needs reliable power"
    rows.append(dict(tech="LTTD", feasible=ok, reason=why, product_tds=site.tds * 0.001, sec=LTTD_SEC,
                     lcow=_money(economies_of_scale(CAPEX_100["LTTD"], Q), Q, "LTTD", LTTD_SEC, tariff),
                     co2=LTTD_SEC * ef, land=0.0, recovery=float("nan"), complexity=COMPLEXITY["LTTD"]))

    # ---- basin solar still
    prod_lm2 = STILL_PROD_LM2 * psh / 5.5
    area = Q * 1000.0 / prod_lm2
    ok, why = True, ""
    if area > site.land_m2:
        ok, why = False, "needs %.0f m2 of land" % area
    capex_s = area * STILL_CAPEX_M2
    rows.append(dict(tech="STILL", feasible=ok, reason=why, product_tds=site.tds * 0.005, sec=0.0,
                     lcow=_money(capex_s, Q, "STILL", 0.0, 0.0),
                     co2=0.0, land=area, recovery=float("nan"), complexity=COMPLEXITY["STILL"]))

    df = pd.DataFrame(rows)
    df["name"] = df["tech"].map(NAMES)
    # water-quality filter (IS 10500 acceptable TDS)
    bad = df["product_tds"] > BIS_ACCEPTABLE_TDS
    df.loc[bad & df["feasible"], "reason"] = "product TDS above 500 mg/L"
    df.loc[bad, "feasible"] = False
    return df

def rank(df, weights=None):
    """weighted multi-criteria score among feasible options (higher = better)"""
    w = weights or dict(cost=0.40, energy=0.20, om=0.20, co2=0.20)
    df = df.copy()
    f = df["feasible"]
    df["score"] = float("nan")
    if f.sum() == 0:
        return df
    def norm(col):
        x = df.loc[f, col]
        if x.max() == x.min():
            return pd.Series(1.0, index=x.index)
        return 1 - (x - x.min()) / (x.max() - x.min())
    s = (w["cost"] * norm("lcow") + w["energy"] * norm("sec")
         + w["om"] * norm("complexity") + w["co2"] * norm("co2"))
    df.loc[f, "score"] = s / sum(w.values())
    df["rank"] = df["score"].rank(ascending=False, method="min")
    return df.sort_values(["feasible", "score"], ascending=[False, False])

SCENARIOS = [
    Site("S1 Island community (Kavaratti-type)", 35000, 8.1, 28, 100, "island", "diesel"),
    Site("S2 Small island hamlet", 35000, 8.1, 28, 10, "island", "diesel"),
    Site("S3 Inland brackish borewell", 2500, 7.6, 27, 20, "inland", "grid"),
    Site("S4 Inland high-salinity well", 8000, 7.4, 27, 20, "inland", "grid"),
    Site("S5 Off-grid inland village", 4000, 7.5, 27, 5, "inland", "none"),
    Site("S6 Single household (drinking)", 3000, 7.5, 27, 0.03, "inland", "none", land_m2=60),
]

if __name__ == "__main__":
    pd.set_option("display.width", 200)
    for s in SCENARIOS:
        print("\n==", s.name)
        r = rank(evaluate(s))
        print(r[["tech", "feasible", "reason", "product_tds", "sec", "lcow", "co2", "land", "score"]].round(2).to_string(index=False))
