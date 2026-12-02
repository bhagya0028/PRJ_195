# PRJ-195 — Low-Cost Desalination Technology for Lakshadweep and Inland Saline Water Sources

**Project ID:** PRJ-195, Panel 16  
**Course:** CSE7102 Mini Project  
**Institution:** Presidency University, Bangalore  
**Date:** September 2026  

---

## 📋 Project Description

A software-based decision-support tool for identifying and comparing low-cost desalination technologies suitable for:

- 🏝️ **Lakshadweep Islands** — coral islands with no natural freshwater, dependent on seawater desalination
- 🌾 **Inland Saline Groundwater** — high-TDS borewells in Rajasthan, Gujarat, AP, Telangana and similar regions

The tool compares five desalination technologies based on water quality, demand, power availability and economic factors, then ranks them using a weighted multi-criteria scoring system.

> ⚠️ **Disclaimer:** All cost and energy values are estimates derived from published literature ranges. They are **not** experimentally validated. Use as a screening aid only — not for plant design or investment decisions.

---

## 🔬 Technologies Compared

| Technology | Abbr. | Best For | Power Needed |
|------------|-------|----------|--------------|
| Reverse Osmosis (Grid/Diesel) | RO | Any salinity, reliable power | Grid or Diesel |
| Solar PV-powered RO | PV-RO | Off-grid, good solar resource | Solar (none) |
| Electrodialysis | ED | Brackish water (TDS ≤ 10,000 mg/L) | Grid or Diesel |
| Low-Temperature Thermal Desalination | LTTD | Lakshadweep islands, ≥50 m³/d | Grid or Diesel |
| Basin Solar Still | STILL | Household scale (< 0.1 m³/d) | None |

---

## 📁 Project Structure

```
PRJ_195/
├── app.py               # Main Streamlit dashboard (run this)
├── desal_model.py       # Core engineering model (backend)
├── run_analysis.py      # Scenario analysis + matplotlib figures
├── build_paper.py       # PDF research paper generator (ReportLab)
├── test_desal.py        # Unit test suite (49 tests, all pass)
├── requirements.txt     # Python dependencies
├── README.md            # This file
├── VIVA_PREPARATION.md  # Viva Q&A and demonstration script
└── results/             # Pre-generated results
    ├── facts.json                      # Key numeric results
    ├── scenario_results.csv            # Full scenario output table
    ├── fig_architecture.png            # System architecture diagram
    ├── fig_lcow_scenarios.png          # Cost comparison chart
    ├── fig_sec_vs_tds.png              # Energy vs TDS chart
    ├── fig_tariff_sensitivity.png      # Tariff sensitivity chart
    └── PRJ_195_Draft_Research_Paper.pdf  # Full IEEE-style paper (after build_paper.py)
```

---

## 🚀 Installation & Running

### Step 1: Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install streamlit pandas numpy matplotlib plotly reportlab Pillow
```

### Step 3: Run the Dashboard

```bash
cd PRJ_195
streamlit run app.py
```

The dashboard will open at **http://localhost:8501** in your browser.

### Step 4: (Optional) Regenerate Analysis Figures & CSV

```bash
python run_analysis.py
```

This regenerates all charts and the `results/` folder contents.

### Step 5: (Optional) Build PDF Research Paper

```bash
python run_analysis.py
python build_paper.py
```

Output: `results/PRJ_195_Draft_Research_Paper.pdf`

### Step 6: Run Unit Tests

```bash
python test_desal.py
```

Expected output: **49 tests PASSED | 0 tests FAILED**

---

## 🌊 How to Use the Dashboard

1. **Select a preset scenario** (sidebar → Scenario Presets), or enter custom values
2. **Enter water quality** — TDS (mg/L), pH, temperature
3. **Enter site parameters** — type (island/inland), daily demand, power source, solar resource
4. **Adjust ranking weights** to reflect your priorities (cost vs energy vs CO₂ vs ease of O&M)
5. Navigate through tabs:
   - **Tab 1: Project Overview** — Problem statement, objectives, quick results
   - **Tab 2: Water Quality** — TDS gauge, BIS classification, computed properties
   - **Tab 3: Analysis** — Energy, cost and CO₂ charts, sensitivity curves
   - **Tab 4: All Scenarios** — Cross-scenario charts, radar plot, tariff sensitivity
   - **Tab 5: Results & Recommendation** — Ranked options and justification
   - **Tab 6: Data Sources & Methodology** — Formulas, assumptions, references
   - **Tab 7: Faculty Presentation** — Full project summary for viva/evaluation

---

## 📊 Reference Scenarios

| Scenario | Description | TDS | Demand | Power |
|----------|-------------|-----|--------|-------|
| S1 | Island community (Kavaratti-type) | 35,000 mg/L | 100 m³/day | Diesel |
| S2 | Small island hamlet | 35,000 mg/L | 10 m³/day | Diesel |
| S3 | Inland brackish borewell | 2,500 mg/L | 20 m³/day | Grid |
| S4 | Inland high-salinity well | 8,000 mg/L | 20 m³/day | Grid |
| S5 | Off-grid inland village | 4,000 mg/L | 5 m³/day | None |
| S6 | Single household (drinking water) | 3,000 mg/L | 0.03 m³/day | None |

---

## 🧮 Key Formulas

### Osmotic Pressure
```
π (bar) = 0.00077 × TDS (mg/L)
```

### RO Specific Energy
```
SEC_hyd = 0.02778 × P × f_T / η × [1/r − e × (1−r)/r]
```
where P = operating pressure, η = 0.75 (pump efficiency), r = recovery, e = energy recovery factor, f_T = temperature correction

### Electrodialysis Specific Energy
```
SEC_ED = 0.25 + 0.22 × (removed_salt in g/L)
```
with 92% removal in a single pass

### Levelised Cost of Water (LCOW)
```
LCOW = [C × CRF + f_om × C] / (Q × 330) + SEC × τ + c_cons
CRF = i(1+i)^n / ((1+i)^n − 1)
```
where C = capital cost, i = 0.08 (discount rate), n = plant life (years), Q = daily demand, τ = electricity tariff, c_cons = consumables cost per m³

### Multi-Criteria Score
```
Score = Σ [w_j × (1 − normalized_metric_j)] for j in {cost, energy, O&M complexity, CO₂}
```
Normalized using min-max scaling; lower metric value → higher normalized score.

---

## 📐 Key Assumptions

| Parameter | Value | Source |
|-----------|-------|--------|
| Seawater RO CAPEX | ₹1.6 lakh per m³/day capacity | Literature estimate |
| Brackish RO CAPEX | ₹0.7 lakh per m³/day | Literature estimate |
| ED CAPEX | ₹1.1 lakh per m³/day | Literature estimate |
| LTTD CAPEX | ₹4.0 lakh per m³/day | Literature estimate |
| Solar PV cost | ₹55,000 per kWp | Literature estimate |
| Solar still cost | ₹4,500 per m² | Literature estimate |
| Grid tariff | ₹7.0 per kWh | Assumed |
| Diesel tariff | ₹20.0 per kWh | Assumed |
| Discount rate | 8% per annum | Standard engineering practice |
| Operating days | 330 days/year | Standard assumption |
| BIS acceptable TDS | 500 mg/L | IS 10500:2012 |
| BIS permissible TDS | 2,000 mg/L | IS 10500:2012 |

All assumptions are from typical ranges in the desalination literature. The tool must be recalibrated with local quotations and plant data before any real investment decision.

---

## ⚠️ Limitations

1. **Not validated against real plants** — costs and energy figures are assumed from literature ranges
2. **Brine disposal not costed** — a significant consideration for inland sites
3. **No membrane ageing model** — membrane replacement intervals are not modelled
4. **No seasonal variation** — assumes constant feed water quality
5. **No hybrid systems** — technologies are evaluated individually only
6. **Very small scales (< 1 m³/day)** — economy-of-scale formula may be inaccurate

---

## 🔮 Future Enhancements

- Replace assumed costs with real quotations from Indian vendors
- Add brine disposal / brine management cost module
- Integrate state groundwater agency (CGWB) borewell TDS data for Indian states
- Add hybrid system evaluation (e.g., RO + ED, solar-assisted LTTD)
- Include membrane replacement scheduling and lifecycle cost
- Add uncertainty / sensitivity analysis with Monte Carlo simulation
- Develop mobile-friendly interface for field use by panchayat officials

---

## 📚 Key References

1. Kim *et al.*, "Energy consumption of SWRO desalination plants," *Applied Energy*, vol. 254, 2019. doi:10.1016/j.apenergy.2019.113652
2. Wang *et al.*, "Solar-thermal desalination pathways," *Science Advances*, vol. 5, eaax0763, 2019.
3. Goosen *et al.*, "Solar desalination review," *Solar Compass*, vol. 5, 2023.
4. Cai *et al.*, "Advances in desalination technology," *Journal of Cleaner Production*, vol. 397, 2023.
5. Elimelech and Phillip, "The future of seawater desalination," *Science*, vol. 333, 2011.
6. IS 10500:2012, BIS Drinking Water Specification, New Delhi, 2012.
7. WHO Guidelines for Drinking-water Quality, 4th ed., Geneva, 2017.
8. Government of India, Lok Sabha Starred Question No. 77 on NIOT LTTD (2009).

---

*PRJ-195 | CSE7102 Mini Project | Presidency University, Bangalore | 2026*
