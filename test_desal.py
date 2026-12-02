# -*- coding: utf-8 -*-
"""
test_desal.py  -  PRJ_195 Unit Tests
Run with:  python test_desal.py
Tests the desal_model.py backend across all scenarios, edge cases and validations.
"""
import sys, os, math
os.environ["PYTHONIOENCODING"] = "utf-8"
import pandas as pd

# -- make sure the model imports cleanly
try:
    import desal_model as dm
    print("[OK] desal_model imported successfully")
except Exception as e:
    print(f"[FAIL] IMPORT ERROR: {e}"); sys.exit(1)

PASS = 0; FAIL = 0

def check(label, cond, detail=""):
    global PASS, FAIL
    if cond:
        print(f"  [PASS] {label}")
        PASS += 1
    else:
        print(f"  [FAIL] {label}  {detail}")
        FAIL += 1

print("\n" + "="*55)
print("TEST 1 - Scenario S1: Lakshadweep island (100 m3/d, diesel)")
print("="*55)
s1 = dm.SCENARIOS[0]
r1 = dm.rank(dm.evaluate(s1))
f1 = r1[r1.feasible]
check("At least one feasible option", len(f1) > 0)
check("RO is feasible",   any(f1.tech == "RO"))
check("PVRO is feasible", any(f1.tech == "PVRO"))
check("LTTD is feasible", any(f1.tech == "LTTD"))
check("ED is NOT feasible (too saline)", not any(r1[r1.tech=="ED"].feasible))
check("Product TDS <= 500 mg/L for all feasible", (f1.product_tds <= 500).all(),
      f"max product TDS = {f1.product_tds.max():.1f}")
check("RO LCOW > 0", r1[r1.tech=="RO"].iloc[0].lcow > 0)
check("Score column present", "score" in r1.columns)
check("Best option has highest score", r1.iloc[0].score >= f1.score.min())

print("\n" + "="*55)
print("TEST 2 - Scenario S2: Small island hamlet (10 m3/d, diesel)")
print("="*55)
s2 = dm.SCENARIOS[1]
r2 = dm.rank(dm.evaluate(s2))
f2 = r2[r2.feasible]
check("RO and PVRO are feasible", set(f2.tech) >= {"RO", "PVRO"})
check("LTTD NOT feasible at 10 m3/d", not any(r2[r2.tech=="LTTD"].feasible))
check("Product TDS <= 500 for feasible", (f2.product_tds <= 500).all())

print("\n" + "="*55)
print("TEST 3 - Scenario S3: Inland brackish borewell (2500 mg/L, grid)")
print("="*55)
s3 = dm.SCENARIOS[2]
r3 = dm.rank(dm.evaluate(s3))
f3 = r3[r3.feasible]
check("At least one feasible option", len(f3) > 0)
check("LTTD NOT feasible (inland)", not any(r3[r3.tech=="LTTD"].feasible))
check("ED feasible (TDS=2500 OK)", any(f3.tech == "ED"))
check("ED product TDS <= 500",
      r3[r3.tech=="ED"].iloc[0].product_tds <= 500 if any(r3.tech=="ED") else False)
check("RO feasible", any(f3.tech == "RO"))
check("RO LCOW > 0", r3[r3.tech=="RO"].iloc[0].lcow > 0)

print("\n" + "="*55)
print("TEST 4 - Scenario S4: Inland high-salinity well (8000 mg/L, grid)")
print("="*55)
s4 = dm.SCENARIOS[3]
r4 = dm.rank(dm.evaluate(s4))
f4 = r4[r4.feasible]
check("RO feasible", any(f4.tech == "RO"))
check("ED NOT feasible (product TDS > 500 at 8000 mg/L)",
      not any(r4[r4.tech=="ED"].feasible))

print("\n" + "="*55)
print("TEST 5 - Scenario S5: Off-grid village (no power)")
print("="*55)
s5 = dm.SCENARIOS[4]
r5 = dm.rank(dm.evaluate(s5))
f5 = r5[r5.feasible]
check("PVRO is feasible (solar ok)", any(f5.tech == "PVRO"))
check("RO NOT feasible (no reliable power)", not any(r5[r5.tech=="RO"].feasible))
check("Grid ED NOT feasible (no power)", not any(r5[r5.tech=="ED"].feasible))
check("PVRO product TDS <= 500", r5[r5.tech=="PVRO"].iloc[0].product_tds <= 500)

print("\n" + "="*55)
print("TEST 6 - Scenario S6: Single household (30 L/d, no power)")
print("="*55)
s6 = dm.SCENARIOS[5]
r6 = dm.rank(dm.evaluate(s6))
f6 = r6[r6.feasible]
check("At least one feasible option", len(f6) > 0)
check("PVRO or STILL feasible", any(f6.tech.isin(["PVRO", "STILL"])))

print("\n" + "="*55)
print("TEST 7 - Different TDS values")
print("="*55)
for tds_val in [300, 2000, 10000, 35000]:
    s = dm.Site(tds=float(tds_val), demand=20,
                site_type="island" if tds_val > 15000 else "inland",
                power="grid", temp=27)
    try:
        r = dm.evaluate(s)
        check(f"TDS={tds_val} evaluates without crash", len(r) == 5,
              f"got {len(r)} rows")
    except Exception as ex:
        check(f"TDS={tds_val} evaluates without crash", False, str(ex))

check("BIS_ACCEPTABLE_TDS is 500", dm.BIS_ACCEPTABLE_TDS == 500.0)

print("\n" + "="*55)
print("TEST 8 - Different temperature values")
print("="*55)
for temp_val in [15, 25, 35]:
    try:
        s = dm.Site(tds=5000, demand=20, site_type="inland", power="grid", temp=float(temp_val))
        d = dm.ro_design(s)
        check(f"Temp={temp_val}C: RO design completes with sec > 0", d["sec"] > 0,
              f"sec={d['sec']:.3f}")
    except Exception as ex:
        check(f"Temp={temp_val}C: RO design completes", False, str(ex))

print("\n" + "="*55)
print("TEST 9 - Invalid / edge case inputs")
print("="*55)
# Very small demand
try:
    s_tiny = dm.Site(tds=5000, demand=0.01, site_type="inland", power="grid", temp=27)
    r_tiny = dm.evaluate(s_tiny)
    check("Very small demand (0.01 m3/d) does not crash", True)
except Exception as e:
    check("Very small demand (0.01 m3/d) does not crash", False, str(e))

# Very high TDS
try:
    s_high = dm.Site(tds=45000, demand=100, site_type="island", power="diesel", temp=30)
    r_high = dm.evaluate(s_high)
    check("Very high TDS (45000) does not crash", True)
    check("At TDS=45000, ED is not feasible", not any(r_high[r_high.tech=="ED"].feasible))
except Exception as e:
    check("Very high TDS (45000) does not crash", False, str(e))

# Cost-only ranking
try:
    r_co = dm.rank(dm.evaluate(dm.SCENARIOS[0]), dict(cost=1, energy=0, om=0, co2=0))
    check("Cost-only ranking (cost=1, rest=0) works", "score" in r_co.columns)
except Exception as e:
    check("Cost-only ranking works", False, str(e))

# No land available
try:
    s_noland = dm.Site(tds=5000, demand=20, site_type="inland", power="none",
                       psh=5.5, land_m2=5.0)
    r_noland = dm.evaluate(s_noland)
    check("No-land site evaluates without crash", True)
    pvro_row  = r_noland[r_noland.tech == "PVRO"].iloc[0]
    still_row = r_noland[r_noland.tech == "STILL"].iloc[0]
    check("PVRO infeasible with tiny land (5 m2)", not pvro_row.feasible)
    check("STILL infeasible with tiny land for 20 m3/d", not still_row.feasible)
except Exception as e:
    check("No-land site evaluates without crash", False, str(e))

print("\n" + "="*55)
print("TEST 10 - Technology comparison and scoring")
print("="*55)
s = dm.SCENARIOS[0]
r = dm.rank(dm.evaluate(s))
f = r[r.feasible]
check("Scores between 0 and 1", ((f.score >= 0) & (f.score <= 1)).all())
check("Results sorted by score descending", (f.score.diff().dropna() <= 0).all())
check("All feasible have product TDS <= 500", (f.product_tds <= 500).all())
check("LCOW formula gives positive values", (f.lcow > 0).all())

crf_val = dm.crf(0.08, 15)
check("CRF(8%, 15 yr) in range 0.10-0.15", 0.10 <= crf_val <= 0.15,
      f"CRF={crf_val:.4f}")

op = dm.osmotic_pressure_bar(35000)
check("Seawater osmotic pressure 20-35 bar", 20 <= op <= 35, f"op={op:.1f} bar")

ro_d = dm.ro_design(dm.SCENARIOS[0])
check("Seawater RO: recovery is about 42%", 0.40 <= ro_d["r"] <= 0.45,
      f"recovery={ro_d['r']:.2f}")
check("Seawater RO: rejection >= 99%", ro_d["rej"] >= 0.99)

print("\n" + "="*55)
print(f"RESULTS: {PASS} tests PASSED | {FAIL} tests FAILED")
print("="*55)
if FAIL == 0:
    print("All tests passed! Backend is working correctly.")
else:
    print(f"WARNING: {FAIL} test(s) failed — review output above.")
sys.exit(0 if FAIL == 0 else 1)
