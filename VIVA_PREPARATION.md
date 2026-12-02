# VIVA PREPARATION GUIDE
## PRJ-195 — Low-Cost Desalination Technology for Lakshadweep and Inland Saline Water Sources
### CSE7102 Mini Project | Presidency University, Bangalore | 2026

---

## 1. Project Explanation in Simple Language

This project is a **software decision-support tool** that helps identify the best desalination
technology for a given site. Instead of building a physical desalination plant, we built a
computer simulation that:

1. Takes basic site information as input (how salty the water is, how much water is needed,
   what power is available, what type of site it is)
2. Runs engineering calculations for five different desalination technologies
3. Filters out technologies that are physically impossible for the given site
4. Ranks the remaining technologies by cost, energy use, CO2 emissions and ease of maintenance
5. Displays the results in an interactive web dashboard

**Think of it as a recommendation engine for water treatment** — similar to how a recommendation
app suggests movies based on your preferences, our tool suggests desalination technologies
based on your water quality and site conditions.

---

## 2. Project Objectives

1. Review published literature on low-cost desalination technologies
2. Build a Python model estimating energy, cost, water quality and CO2 for five technologies
3. Implement feasibility filters based on site type, power and water quality standards
4. Rank technologies using a weighted multi-criteria scoring system
5. Present results in an interactive Streamlit dashboard
6. Test the model on six representative scenarios for India

---

## 3. Why Lakshadweep?

Lakshadweep is a Union Territory of India consisting of 36 coral islands in the Arabian Sea.

**Key reasons it is chosen:**
- The islands have **no rivers, no lakes** and no natural surface freshwater
- The only natural freshwater is a **thin groundwater lens** beneath the coral — easily
  contaminated by saltwater intrusion if over-extracted
- All freshwater currently comes from **desalination or rainwater harvesting**
- The islands have **unique geography** — deep cold seawater exists very close to shore
  (within 1-2 km), which makes LTTD (Low-Temperature Thermal Desalination) technically
  possible here and almost nowhere else in India
- NIOT (National Institute of Ocean Technology) already operates LTTD plants at Kavaratti,
  Agatti and Minicoy — making this a real, documented use-case

---

## 4. Why Inland Saline Water?

Large parts of inland India have **saline groundwater** that is unfit to drink:

- States affected: Rajasthan, Gujarat, Haryana, parts of Andhra Pradesh and Telangana
- Borewells in these areas produce water with TDS of 2,000–15,000 mg/L
- BIS (IS 10500:2012) acceptable limit is **500 mg/L**
- Conventional filtration cannot remove dissolved salts — desalination is required
- These are often remote villages with **no grid power or limited power**

The inland scenario is very different from Lakshadweep:
- No seawater access, so LTTD is not applicable
- Lower salinity (brackish, not seawater), so different technologies may work better
- May be off-grid, so solar-powered options become important

---

## 5. Why RO, ED and LTTD?

Three primary technologies are compared because:

**Reverse Osmosis (RO):**
- Most widely deployed desalination technology globally
- Works for any salinity (brackish to seawater)
- Well-established in India — many small-scale plants exist
- Included as the **baseline comparison** technology

**Electrodialysis (ED):**
- Ion-selective process — more energy-efficient than RO at low salinity
- Better suited for brackish water (TDS < 10,000 mg/L)
- Higher water recovery than RO
- Relevant for inland saline groundwater treatment

**LTTD (Low-Temperature Thermal Desalination):**
- Developed specifically by India's NIOT for Lakshadweep islands
- Exploits the ocean temperature gradient between warm surface and cold deep water
- No high-pressure membranes — lower maintenance
- **Unique to island environments** with deep cold seawater

(We also include Solar PV-RO and Basin Solar Still as additional options for off-grid sites.)

---

## 6. How the Application Works

```
User Input (Sidebar)
      ↓
Validation and Pre-Processing
 - Range checks for TDS, pH, temp
 - Classify water type (fresh/brackish/saline/seawater)
      ↓
Technology Screening (Feasibility Filters)
 - Is reliable power available? (RO, ED need grid/diesel)
 - Is it an island site? (LTTD requires deep cold seawater)
 - Is salinity in the right range? (ED: TDS ≤ 10,000 mg/L)
 - Is land available? (Solar still, PV-RO need land)
 - Does product TDS meet BIS 500 mg/L limit?
      ↓
Performance and Cost Model
 - Specific Energy Consumption (kWh/m³)
 - Product TDS (mg/L)
 - Levelised Cost of Water — LCOW (INR/m³)
 - CO2 intensity (kg/m³)
 - Land requirement (m²)
 - Recovery ratio
      ↓
Multi-Criteria Ranking
 - Min-max normalise each criterion
 - Weighted sum: Cost (40%), Energy (20%), O&M (20%), CO2 (20%)
      ↓
Streamlit Dashboard Display
 - Charts, tables, recommendations, CSV download
```

---

## 7. Explanation of Each Module

### desal_model.py — The Core Backend
- Contains the `Site` dataclass: stores all input parameters
- `ro_design(site)`: computes RO operating pressure, recovery ratio, specific energy
- `evaluate(site)`: runs all five technologies for a given site, returns a DataFrame
- `rank(df, weights)`: scores and ranks feasible technologies
- `SCENARIOS`: list of 6 pre-defined reference scenarios

### app.py — The Streamlit Dashboard
- **Tab 1 - Project Overview**: Introduction, problem statement, objectives, quick results
- **Tab 2 - Water Quality**: TDS gauge, BIS classification, computed osmotic pressure
- **Tab 3 - Analysis**: Energy, cost, CO2 bar charts; SEC vs TDS sensitivity curve
- **Tab 4 - All Scenarios**: Cross-scenario comparison, radar chart, tariff sensitivity
- **Tab 5 - Results & Recommendation**: Ranked options, detailed recommendation card
- **Tab 6 - Data Sources & Methodology**: Full transparency on formulas and assumptions
- **Tab 7 - Faculty Presentation**: Complete project summary for evaluation

### run_analysis.py — Batch Analysis Script
- Runs all 6 scenarios and saves results to `results/scenario_results.csv`
- Generates 4 matplotlib charts saved as PNG files

### build_paper.py — PDF Report Generator
- Generates a full IEEE-style research paper PDF
- Uses ReportLab for professional formatting
- Output: `results/PRJ_195_Draft_Research_Paper.pdf`

### test_desal.py — Unit Tests
- 49 automated tests covering all 6 scenarios, edge cases and formula validation
- Run: `python test_desal.py`

---

## 8. Explanation of All Formulas

### 8.1 Osmotic Pressure
```
π (bar) = 0.00077 × TDS (mg/L)
```
**What it means:** Osmotic pressure is the minimum pressure needed to push water through a
semi-permeable membrane against the concentration gradient. Higher salinity = higher osmotic
pressure = more energy needed.

**Why 0.00077?** This coefficient gives ~27 bar at 35,000 mg/L (standard seawater), consistent
with the well-known seawater osmotic pressure value.

### 8.2 RO Specific Energy
```
SEC_hyd = 0.02778 × P × fT / η × [1/r − e × (1−r)/r]
```
**Variables:**
- P = operating pressure (bar) = osmotic pressure + fouling margin
- fT = temperature correction = 1 − 0.008 × (T − 25), clamped to [0.85, 1.15]
- η = pump efficiency = 0.75 (standard assumption)
- r = water recovery ratio (fraction of feed that becomes product)
- e = energy recovery device efficiency (0 for small plants, 0.9 for large plants)
- 0.02778 = unit conversion factor (bar·m³ → kWh)

**Additional allowance:** 0.6 kWh/m³ for seawater; 0.3 kWh/m³ for brackish (intake, pre-treatment, post-treatment)

### 8.3 Electrodialysis Specific Energy
```
SEC_ED = 0.25 + 0.22 × (removed_salt in g/L)
```
Where removed_salt = feed_TDS × 0.92 (92% single-pass removal)

**Why this formula?** ED energy scales with the amount of salt removed (the number of ions moved
through the membranes), not with water volume. At low salinity, less salt needs to be moved,
so ED uses less energy than RO.

### 8.4 Economy of Scale for Capital Cost
```
CAPEX = max(MIN_CAPEX, CAPEX_100 × 100 × (Q / 100)^0.8)
```
**Explanation:** Larger plants are cheaper per unit of capacity. The exponent 0.8 (similar to
the "six-tenths rule" in chemical engineering) captures this effect.

### 8.5 Levelised Cost of Water (LCOW)
```
LCOW = [C × CRF + f_om × C] / (Q × 330) + SEC × τ + c_cons

CRF = i × (1 + i)^n / ((1 + i)^n − 1)
```
**Components:**
- Capital recovery component: amortises the upfront investment over the plant life
- O&M component: ongoing operation and maintenance costs
- Energy component: SEC × electricity tariff
- Consumables: membrane replacement, chemicals

**CRF at 8% over 15 years = 0.1168** (meaning you pay back 11.68% of capital per year)

### 8.6 Multi-Criteria Score
```
Score = (wc × norm_cost + we × norm_energy + wo × norm_OM + wg × norm_CO2) / sum(weights)
```
Where each `norm_X = 1 − (X − X_min) / (X_max − X_min)` → lower cost = score closer to 1.

---

## 9. Dataset Sources and Assumptions

**Important:** This project does NOT use a downloadable dataset or measured experimental data.

All parameter values are **assumptions derived from published engineering literature ranges**.
The six scenarios are **illustrative scenarios** constructed by the project team.

| Parameter | Value Used | Source |
|-----------|-----------|--------|
| Seawater TDS | 35,000 mg/L | Standard seawater salinity (well-established) |
| BIS Acceptable TDS | 500 mg/L | IS 10500:2012 (Bureau of Indian Standards) |
| Seawater RO CAPEX | Rs 1.6 lakh/m³/d | Literature estimate |
| Grid tariff | Rs 7/kWh | Assumed average Indian industrial tariff |
| Diesel tariff | Rs 20/kWh | Assumed (includes logistics to islands) |
| CO2 factor (grid) | 0.71 kg/kWh | CEA India 2021 / IPCC |
| LTTD energy | 4 kWh/m³ | Published NIOT reports (approximate) |
| Basin still output | 3 L/m²/day | Commonly cited for Indian conditions |

---

## 10. System Architecture

```
┌────────────────────────────────────────────────────────────┐
│                    USER INTERFACE                           │
│              Streamlit Dashboard (app.py)                   │
│    Sidebar inputs → 7 tabs → Charts + Recommendations       │
└──────────────────────────┬─────────────────────────────────┘
                           │ calls
┌──────────────────────────▼─────────────────────────────────┐
│                   CORE MODEL (desal_model.py)               │
│  Site dataclass → evaluate() → rank() → DataFrame          │
│                                                             │
│  Technologies: RO | PVRO | ED | LTTD | Solar Still          │
│  Outputs: SEC | LCOW | CO2 | Product TDS | Recovery | Land  │
└──────────────────────────┬─────────────────────────────────┘
                           │
┌──────────────────────────▼─────────────────────────────────┐
│                 ANALYSIS & REPORTING                         │
│  run_analysis.py → figures + scenario_results.csv           │
│  build_paper.py → PRJ_195_Draft_Research_Paper.pdf          │
│  test_desal.py → 49 automated unit tests                    │
└────────────────────────────────────────────────────────────┘
```

---

## 11. Technology Comparison Summary

| Criterion | RO | PV-RO | ED | LTTD | Solar Still |
|-----------|-----|-------|-----|------|-------------|
| Salinity range | Any | Any | ≤10,000 mg/L | Seawater only | Any |
| Power needed | Grid/Diesel | Solar (none) | Grid/Diesel | Grid/Diesel | None |
| Energy (kWh/m³) | 3–10 (seawater) | Same as RO | 0.5–2 (brackish) | ~4 | 0 |
| Relative cost | Medium | High upfront | Medium-high | High upfront | Low |
| CO2 | Moderate-High | Zero | Moderate | Moderate | Zero |
| Maintenance | Medium | Medium | Medium | Low-medium | Very low |
| Scale suitable | Any | Any | Any | ≥50 m³/d | Household only |
| Land needed | Minimal | Moderate | Minimal | Minimal | Very large |

---

## 30 LIKELY VIVA QUESTIONS AND ANSWERS

---

### Section A — Basics and Motivation

**Q1. What is TDS and why does it matter?**

TDS stands for Total Dissolved Solids — the total concentration of all dissolved minerals,
salts and metals in water, measured in milligrams per litre (mg/L). It is the primary
indicator of water salinity. The Bureau of Indian Standards (IS 10500:2012) sets the
acceptable TDS limit for drinking water at 500 mg/L. Water above this limit can cause
health problems and tastes unpleasant. Seawater has ~35,000 mg/L TDS — 70 times too salty.

**Q2. What is desalination?**

Desalination is the process of removing dissolved salts from saline or brackish water to
produce water safe for drinking. It includes technologies such as:
- **Membrane processes** (Reverse Osmosis, Electrodialysis) — use pressure or electric field
- **Thermal processes** (LTTD, solar stills) — use heat to evaporate and re-condense water

**Q3. Why is Lakshadweep special for this project?**

Lakshadweep has two unique characteristics that make it an ideal case study:
1. **No natural freshwater** — total dependence on desalination
2. **Ocean thermal gradient** — deep cold seawater close to shore enables LTTD, a technology
   that works almost nowhere else in India

NIOT already operates LTTD plants at Kavaratti (since 2005), Agatti and Minicoy, providing
real-world validation for our modelling.

**Q4. What Indian standard do you use for water quality?**

IS 10500:2012 — the Bureau of Indian Standards drinking water specification.
- Acceptable TDS limit: 500 mg/L
- Permissible limit (when no other source available): 2,000 mg/L
- pH range: 6.5–8.5

Our tool uses the stricter 500 mg/L limit to filter technologies.

**Q5. What is osmotic pressure?**

Osmotic pressure is the pressure required to prevent water from flowing through a
semi-permeable membrane from the dilute side to the concentrated side.

For RO, we must apply hydraulic pressure **higher** than the osmotic pressure to push
pure water from the saline side to the product side.

We use the linear approximation:
**π = 0.00077 × TDS (mg/L)**

This gives ~27 bar for seawater (35,000 mg/L) — consistent with published values.

---

### Section B — Technologies

**Q6. How does Reverse Osmosis work?**

RO forces water through a semi-permeable membrane at high pressure (above osmotic pressure).
Water molecules pass through; dissolved salt ions are rejected. The concentrated brine is
discharged and the permeate (product) is purified water.

Key numbers: Recovery 42% for seawater, 50-80% for brackish. Salt rejection 99.5% (seawater).

**Q7. What is specific energy consumption (SEC)?**

SEC is the energy required to produce one cubic metre of product water, measured in kWh/m³.
It is the most important energy metric for comparing desalination technologies.

For seawater RO, SEC is typically 3–7 kWh/m³. The thermodynamic minimum is ~1 kWh/m³
(this cannot be beaten regardless of technology). Our model uses the formula:
SEC_hyd = 0.02778 × P × fT / η × [1/r − e × (1−r)/r]

**Q8. How does Electrodialysis differ from RO?**

| Aspect | RO | ED |
|--------|-----|-----|
| Mechanism | Pressure drives water through membrane | Electric field drives ions through membrane |
| Energy scales with | Volume of water (osmotic pressure) | Amount of salt removed |
| Best salinity range | Any | Brackish (< 10,000 mg/L) |
| Energy at low TDS | Relatively high | Relatively low |
| Water recovery | 42-80% | Up to 90% |

ED is more energy-efficient at low salinity because less energy is needed to move fewer ions.

**Q9. What is LTTD and why is it only for Lakshadweep?**

LTTD = Low-Temperature Thermal Desalination.

It works by exploiting the **temperature difference** between warm surface seawater (~28°C)
and cold deep seawater (~6-8°C at 500 m depth). Warm water is flash-evaporated in a vacuum
chamber at low pressure. The vapour condenses on a heat exchanger cooled by the cold water.
The condensate is pure distillate.

It only works at Lakshadweep (and similar islands) because:
- Deep cold seawater must be close to shore (within 1–2 km) — unique to coral islands
- Not available at inland or mainland coastal sites where the continental shelf slopes gradually

**Q10. What is a Basin Solar Still?**

A shallow blackened basin filled with saline water, covered by a transparent sloping glass or
plastic cover. Solar radiation heats the water and evaporates it. Vapour condenses on the
cooler cover surface and drips into a collection trough.

Productivity: ~3 litres per square metre per day at 5.5 peak sun hours.

Limitation: Very low output — requires 333 m² just to produce 1 m³/day. Only viable at
household scale (20–50 litres/day).

**Q11. What is PV-RO?**

Solar Photovoltaic-powered Reverse Osmosis — same RO membrane process but powered by a
solar PV array instead of grid/diesel electricity. Water storage tanks replace batteries.
The plant runs during daylight and fills storage tanks for use at night.

Key advantage: Zero fuel cost and zero CO2 during operation.
Key disadvantage: Higher upfront capital cost; requires land for PV panels.

---

### Section C — Model and Calculations

**Q12. What is the LCOW formula?**

LCOW = Levelised Cost of Water (INR per m³ of product water).

```
LCOW = [C × CRF + f_om × C] / (Q × 330) + SEC × τ + c_cons
```

- C = Capital cost (INR)
- CRF = Capital Recovery Factor = i(1+i)^n / ((1+i)^n - 1) at discount rate i, over n years
- f_om = O&M fraction of CAPEX per year (3-4%)
- Q = daily demand (m³/day)
- 330 = operating days per year
- SEC = specific energy (kWh/m³)
- τ = electricity tariff (INR/kWh)
- c_cons = consumables cost per m³

**Q13. What is the Capital Recovery Factor (CRF)?**

CRF converts a one-time capital cost into an equivalent annual payment over the plant life,
at a given discount rate. It is the same concept as EMI (Equated Monthly Instalment) in
banking.

At 8% discount rate and 15-year plant life: CRF = 0.1168 (you pay back 11.68% of capital
per year as equivalent annualised cost).

**Q14. What is economy of scale in this model?**

CAPEX = max(MIN_CAPEX, CAPEX_100 × 100 × (Q / 100)^0.8)

The exponent 0.8 means that doubling plant capacity increases cost by only 2^0.8 = 1.74 times
(not 2 times). Larger plants are cheaper per unit of output — this is the economy of scale.

**Q15. How is the multi-criteria score calculated?**

For each feasible technology and each criterion (cost, energy, O&M complexity, CO2):
1. Find the min and max values across all feasible technologies
2. Normalize: score = 1 − (value − min) / (max − min) [lower is better, so invert]
3. Weighted sum: Score = wc × norm_cost + we × norm_energy + wo × norm_OM + wg × norm_CO2
4. Divide by sum of weights

Result: Score between 0 (worst) and 1 (best). The technology with the highest score is recommended.

**Q16. How do you decide which technology is "feasible"?**

A technology is feasible if it passes ALL of these filters:
1. **Power check**: RO and ED need reliable power (grid or diesel). No power = infeasible.
2. **Site type**: LTTD needs island site (deep cold seawater). Inland = infeasible for LTTD.
3. **TDS range**: ED not suitable above 10,000 mg/L TDS.
4. **Minimum scale**: LTTD not viable below 50 m³/day.
5. **Land**: PV-RO and solar still need sufficient land for panels/still area.
6. **Product quality**: Product TDS must be ≤ 500 mg/L (BIS acceptable limit).

**Q17. What is water recovery ratio?**

The fraction of feed water that becomes product water.

For seawater RO: 42% (every 100 litres of seawater → 42 litres of product + 58 litres of brine)
For brackish RO: 50-80% (depends on feed salinity)
For ED: 80-90% (high recovery)
For LTTD and solar still: not defined in the same way (evaporation-condensation processes)

**Q18. What is salt rejection?**

Salt rejection is the percentage of dissolved salts that the membrane prevents from passing
into the product water.

Seawater RO membrane: 99.5% rejection
Brackish RO membrane: 98.5% rejection

Product TDS = Feed TDS × (1 − rejection)
At 99.5% rejection: 35,000 mg/L → 175 mg/L product TDS ✓ (below BIS 500 limit)

---

### Section D — Results and Discussion

**Q19. What is the best technology for Lakshadweep islands?**

For a 100 m³/day island community on diesel power (Scenario S1):
- **RO is cheapest** at ~Rs 300-400/m³ (depends on diesel tariff)
- **PV-RO becomes cheaper** when diesel tariff exceeds ~Rs 28/kWh
- **LTTD is feasible** but more expensive under our assumed capital costs — it would become
  competitive if its capital cost reduces to ~65-70% of current estimates

**Key insight:** The electricity price is the dominant factor for island scenarios.

**Q20. What is the best technology for inland saline water?**

For brackish groundwater (Scenario S3, 2,500 mg/L) with grid power:
- Both **RO and ED** are feasible
- ED uses slightly less energy (0.76 vs 0.92 kWh/m³) but costs slightly more (higher CAPEX)
- With default weights (balanced cost + energy + CO2), ED ranks first
- With cost-only weighting, RO ranks first

**Key insight:** The choice between RO and ED for brackish water depends on the priority
given to energy vs cost.

**Q21. What happens for off-grid sites?**

For off-grid villages (Scenario S5, 4,000 mg/L, no power):
- **PV-RO is the only feasible option** — conventional RO and ED need reliable power
- Solar still requires too much land for even 5 m³/day (would need ~1,700 m²)
- PV-RO cost is significantly higher than grid-powered RO — this is the "solar premium"

**Q22. At what TDS does ED become infeasible?**

ED becomes infeasible (product TDS > 500 mg/L) when:
Feed TDS × (1 − 0.92) > 500 mg/L
→ Feed TDS > 500 / 0.08 = 6,250 mg/L

So for feeds above ~6,250 mg/L, a single-pass ED cannot meet the BIS 500 mg/L limit.
In our model this corresponds to roughly 8,000 mg/L (Scenario S4) where ED is infeasible.

**Q23. What is the tariff sensitivity result?**

For the island scenario S1 (diesel-powered RO at 100 m³/day):
- As diesel tariff increases, RO cost increases linearly (energy cost is a major component)
- PV-RO cost is independent of tariff (solar has zero fuel cost)
- The two lines cross at approximately **Rs 28/kWh** — above this, PV-RO is cheaper
- Since diesel shipped to remote islands is expensive, this crossover point is relevant

**Q24. Why is LTTD more expensive than RO in your model?**

Under our assumed CAPEX of Rs 4 lakh per m³/day capacity (driven by the deep-water intake
pipeline cost), LTTD's levelised cost is higher than RO.

For LTTD to be cheaper than RO at current tariffs, its capital cost would need to fall to
approximately **60-70% of our assumed value**.

However, LTTD has real advantages not fully captured in this cost-only view:
- No membrane replacement costs (membranes are expensive and need periodic replacement)
- Very pure product water
- 20-year plant life vs 15 for RO
- Uses a renewable (ocean thermal) energy source

---

### Section E — Software and Technical

**Q25. Why did you choose Python and Streamlit?**

- **Python**: The standard language for scientific computing. NumPy and Pandas make
  mathematical modelling straightforward.
- **Streamlit**: An open-source Python library for building web dashboards. It converts
  Python scripts into interactive web applications without requiring web development
  expertise. Ideal for academic prototypes.
- **Plotly**: Interactive chart library for professional visualizations.
- **ReportLab**: PDF generation library for creating the research paper.

**Q26. How does the application ensure inputs are valid?**

Multiple validation layers:
1. **Streamlit widgets**: `number_input` enforces min/max ranges automatically
2. **Visual alerts**: pH outside IS 10500 range → warning message displayed
3. **Feasibility filters**: in `desal_model.py`, each technology is checked against constraints
4. **Product quality filter**: if product TDS > 500 mg/L, the technology is marked infeasible

**Q27. What does the Reset button do?**

The Reset button restores all sidebar inputs to the default values (Scenario S1: Lakshadweep
island community, 35,000 mg/L TDS, 100 m³/day, diesel power) and resets all ranking weights
to their defaults (cost=0.4, energy=0.2, O&M=0.2, CO2=0.2).

**Q28. How does the CSV download work?**

The `download_csv()` function uses `df.to_csv()` to convert the results DataFrame to a
comma-separated string, then encodes it to UTF-8 bytes. Streamlit's `download_button`
widget provides the download link in the browser.

**Q29. What tests did you run to validate the model?**

We wrote 49 automated unit tests in `test_desal.py`:
- Tests for all 6 reference scenarios (correct feasibility, correct product TDS, positive LCOW)
- Tests for edge cases (very small demand, very high TDS, no land available, no power)
- Tests for all TDS ranges: 300, 2000, 10000, 35000 mg/L
- Tests for temperature variations: 15°C, 25°C, 35°C
- Formula validation: CRF range, osmotic pressure range, RO recovery, salt rejection

**Result: 49/49 tests pass.**

**Q30. What are the main limitations of this project?**

1. **Not validated against real plants**: All cost and energy figures are assumed from
   literature ranges — not measured at actual installations
2. **No brine disposal cost**: Inland brine disposal is a real and significant cost not modelled
3. **No membrane ageing**: Membrane degradation and replacement scheduling not modelled
4. **No seasonal variation**: Feed TDS and temperature assumed constant year-round
5. **No hybrid systems**: Technologies evaluated individually — combinations not modelled
6. **Economy of scale formula**: May be inaccurate at very small (<0.1 m³/d) or very large
   (>1,000 m³/d) scales

---

## 12. Future Scope

1. Replace assumed capital costs with real vendor quotations from Indian suppliers
2. Integrate actual TDS data from CGWB (Central Ground Water Board) state surveys
3. Add brine disposal / brine management cost module
4. Evaluate hybrid systems (RO + ED, solar-assisted LTTD)
5. Add Monte Carlo uncertainty analysis to quantify sensitivity to assumptions
6. Develop mobile-friendly version for use by gram panchayat officials in the field
7. Pilot one scenario with a small physical RO or solar still unit to validate model estimates

---

## 13. Five-Minute Project Demonstration Script

**[0:00–0:30] — Introduction (30 seconds)**

"This project addresses a critical water scarcity challenge in India. Lakshadweep islands
have no natural freshwater, and large parts of inland India have groundwater that is too
salty to drink. We built a decision-support tool to identify the most suitable low-cost
desalination technology for any given site. Let me demonstrate."

**[0:30–1:30] — Live Demo: Island Scenario (1 minute)**

1. Open `http://localhost:8501` in browser
2. In the sidebar, select the preset "S1 - Lakshadweep island community (100 m3/d)"
3. Point out: TDS = 35,000 mg/L, diesel power, demand = 100 m³/day
4. The water type badge shows "Seawater" in red
5. Quick Summary at top shows the recommended technology

"For a 100 m³/day island community on diesel power, the tool recommends Reverse Osmosis
at approximately Rs 350/m³, using about 7 kWh/m³. Solar PV-RO and LTTD are also feasible."

**[1:30–2:30] — Tab 3: Analysis Charts (1 minute)**

1. Click Tab 3 (Analysis)
2. Show the energy comparison bar chart — point out RO vs LTTD vs PV-RO energy
3. Show the LCOW cost comparison
4. Show the SEC vs TDS sensitivity curve — explain where RO and ED lines cross

"This chart shows that at low salinity, Electrodialysis uses less energy than RO. The
crossover is at about 5 g/L TDS. Below that, ED is more energy-efficient."

**[2:30–3:30] — Tab 4: Tariff Sensitivity (1 minute)**

1. Click Tab 4 (All Scenarios)
2. Scroll to the Electricity Tariff Sensitivity chart
3. Point to the crossover line

"This is an important finding. The vertical line shows that when diesel cost exceeds about
Rs 28/kWh, Solar PV-RO becomes cheaper than diesel-powered RO — because solar has zero
fuel cost. Since diesel shipped to Lakshadweep is expensive, solar is a strong candidate."

**[3:30–4:30] — Inland Scenario (1 minute)**

1. In the sidebar, select "S3 - Inland brackish borewell (2500 mg/L)"
2. Show Tab 5 (Results & Recommendation)
3. Point out the recommendation card — ED or RO

"For inland brackish water at 2,500 mg/L with grid power, both ED and RO are feasible.
ED uses less energy and ranks first with our default weights. This is very different from
the island scenario — the tool automatically adapts to the site conditions."

**[4:30–5:00] — Backend and Documentation (30 seconds)**

1. Show Tab 6 (Data Sources & Methodology) briefly
2. Mention the 49 unit tests that all pass

"All cost and energy figures are model estimates from published literature — clearly
documented in Tab 6. The tool is academically honest about what it can and cannot establish.
We also have 49 automated tests verifying the backend calculations, and a full IEEE-style
research paper generated from the model's outputs."

---

## 14. Key Numerical Results to Remember

| Scenario | Best Technology | Cost (INR/m³) | Energy (kWh/m³) |
|----------|----------------|---------------|-----------------|
| S1 Island 100 m³/d | RO | ~350–420 | ~7.3 |
| S2 Island 10 m³/d | RO | ~600–800 | ~7.3 |
| S3 Inland 2500 mg/L | ED or RO | ~100–180 | ~0.76–0.92 |
| S4 Inland 8000 mg/L | RO | ~200–300 | ~1.8 |
| S5 Off-grid village | PV-RO | ~300–450 | ~1.5 |
| S6 Household 30 L/d | PV-RO or Solar Still | High per m³ | Very low |

PV-RO becomes cheaper than diesel-RO at **~Rs 28/kWh** electricity tariff (island S1).
ED is infeasible above **~6,250 mg/L** feed TDS (product TDS exceeds BIS 500 mg/L limit).

---

*PRJ-195 | VIVA PREPARATION | CSE7102 Mini Project | Presidency University, Bangalore | 2026*
