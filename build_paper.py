import pandas as pd, json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                Image, KeepTogether, PageBreak)
import desal_model as dm

R = "results/"
df = pd.read_csv(R + "scenario_results.csv")
facts = json.load(open(R + "facts.json"))["facts"]

def row(sc, tech):
    return df[(df.scenario.str.startswith(sc)) & (df.tech == tech)].iloc[0]

body = ParagraphStyle("body", fontName="Times-Roman", fontSize=10.5, leading=13.6, alignment=TA_JUSTIFY, spaceAfter=6)
h1 = ParagraphStyle("h1", fontName="Times-Bold", fontSize=12, leading=15, spaceBefore=10, spaceAfter=5)
h2 = ParagraphStyle("h2", fontName="Times-BoldItalic", fontSize=10.5, leading=13, spaceBefore=6, spaceAfter=3)
title = ParagraphStyle("title", fontName="Times-Bold", fontSize=17, leading=21, alignment=TA_CENTER, spaceAfter=8)
auth = ParagraphStyle("auth", fontName="Times-Roman", fontSize=11, leading=14, alignment=TA_CENTER)
small = ParagraphStyle("small", fontName="Times-Roman", fontSize=9.2, leading=11.4, alignment=TA_LEFT)
smallb = ParagraphStyle("smallb", parent=small, fontName="Times-Bold")
cap = ParagraphStyle("cap", fontName="Times-Italic", fontSize=9.2, leading=11.4, alignment=TA_CENTER, spaceBefore=3, spaceAfter=9)
abst = ParagraphStyle("abst", parent=body, fontSize=10, leading=12.8, leftIndent=0.7*cm, rightIndent=0.7*cm)
ref = ParagraphStyle("ref", parent=body, fontSize=9.4, leading=11.8, leftIndent=0.8*cm, firstLineIndent=-0.8*cm, spaceAfter=3, alignment=TA_LEFT)
eq = ParagraphStyle("eq", parent=body, alignment=TA_CENTER, fontName="Times-Italic", spaceBefore=2, spaceAfter=6)

def P(t, s=body): return Paragraph(t, s)
def fig(path, w, caption):
    from PIL import Image as PI
    iw, ih = PI.open(path).size
    return KeepTogether([Image(path, width=w, height=w * ih / iw), P(caption, cap)])

def table(data, widths, hdr=True, fs=small):
    t = Table([[Paragraph(str(c), smallb if (hdr and i == 0) else fs) for c in r] for i, r in enumerate(data)],
              colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef5")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]))
    return t

S = []
S += [P("Screening Low-Cost Desalination Options for Lakshadweep and Inland Saline Water Sources: A Literature Review and a Software Decision-Support Prototype", title)]
S += [P("B.Tech Final Year Mini Project — PRJ_195", auth), Spacer(1, 3),
      P("School of Computer Science and Engineering, Presidency University, Bangalore, India", auth),
      P("Mini Project CSE7102, Project ID PRJ_195 (Panel 16)", auth), Spacer(1, 3),
      P("<i>Draft manuscript, September 2026</i>", auth), Spacer(1, 10)]

s1, s2, s3, s4, s5, s6 = [row(x, "RO") for x in ["S1", "S2", "S3", "S4", "S5", "S6"]]
pv1 = row("S1", "PVRO"); lt1 = row("S1", "LTTD"); ed3 = row("S3", "ED"); pv5 = row("S5", "PVRO")
abstract = (
 "<b>Abstract.</b> Lakshadweep has no natural freshwater source beyond a thin, easily contaminated groundwater lens, and large parts of inland India sit on "
 "saline groundwater that is not fit to drink. Desalination is the obvious answer, but the technologies that work well at city scale, mainly reverse osmosis (RO), "
 "are expensive to install and to run for a small remote community. In this paper we review recent literature on low-cost and renewable-powered desalination "
 "and then build a small Python decision-support tool that screens five options (RO, solar PV-powered RO, electrodialysis, low temperature thermal desalination, and basin solar stills) for a given site. "
 "The tool takes feed salinity, pH, temperature, daily demand, site type and power availability as input, estimates specific energy use, product salinity, "
 "cost of water and CO<sub>2</sub> per cubic metre, and ranks the feasible options. We ran six representative scenarios. "
 f"For a 100 m<super>3</super>/day island community on diesel power, conventional RO came out cheapest at about INR {s1.lcow:.0f}/m<super>3</super> in our model, and solar PV-RO became the cheaper choice only when electricity cost went above roughly INR {facts['cross_pv_tariff']:.0f}/kWh. "
 f"For inland brackish water (2,500 mg/L) RO and electrodialysis were close, and for off-grid sites PV-RO was the only practical option other than very small solar stills. "
 "All cost and energy parameters are assumptions taken from ranges reported in the literature and have not been validated against plant data, so the results should be read as a screening aid, not a design."
)
S += [P(abstract, abst), P("<b>Keywords:</b> desalination, Lakshadweep, saline groundwater, reverse osmosis, solar desalination, decision support, Streamlit", abst), Spacer(1, 4)]

# ---------------------------------------------------------------- I
S += [P("I. Introduction", h1)]
S += [P("Access to safe drinking water is basic, and yet it is still uneven in India. Two very different regions show the problem clearly. The islands of Lakshadweep are surrounded by seawater but have very little land, so rainwater and a shallow groundwater lens are the only natural freshwater, and both are vulnerable to overuse and seawater intrusion. In the interior of the country, particularly in dry states, many borewells produce water whose salt content is far above what people can comfortably or safely drink. In both cases the water is plentiful in quantity but unusable in quality.")]
S += [P("Desalination removes dissolved salts and can make such water potable. The catch is cost. Reverse osmosis, the dominant technology worldwide, forces water through a membrane using high pressure, and that takes electricity. Reviews of seawater RO plants report actual energy use several times higher than the thermodynamic minimum of about 1 kWh per cubic metre [1], [9]. Plants also need pretreatment, spare membranes, chemicals and a trained operator. For a village or a small island, where power may come from diesel generators and where technicians are far away, those requirements matter as much as the purchase price.")]
S += [P("India already has home-grown experience in this area. The National Institute of Ocean Technology (NIOT) developed low temperature thermal desalination (LTTD), which flash-evaporates warm surface seawater at low pressure and condenses the vapour using cold water pumped from depth. A 100,000 litre/day plant began operating at Kavaratti in 2005 [12], and similar plants were set up at Agatti and Minicoy. Yet news reports note that these plants still depend on diesel generators for power [13], which is a real problem on islands where diesel has to be shipped in.")]
S += [P("Because the choice of technology depends so heavily on the local situation (how salty the water is, how much is needed, what power is available), a decision aid is more useful than a single recommendation. This project therefore has two parts. The first is a review of recent literature. The second is a software prototype that lets a user enter site conditions and see which desalination option looks most suitable, along with estimated water quality, energy use and cost. The prototype is intentionally software-only: it lets us compare options before anyone spends money on hardware.")]

# ---------------------------------------------------------------- II
S += [P("II. Problem Statement and Objectives", h1)]
S += [P("Lakshadweep and inland saline regions lack reliable freshwater even though saline water is abundant. Existing methods such as RO can need high energy, costly infrastructure and regular maintenance, which makes them a poor fit for small and remote communities. What is needed is a low-cost, energy-efficient, sustainable and easy-to-maintain solution that can be adapted to different saline sources.")]
S += [P("Our objectives are:")]
for t in ["to review recent work on conventional, renewable-powered and low-cost desalination and identify where it falls short for small remote sites;",
          "to build a Python model that estimates salt removal, energy use, cost and emissions for several technologies from a small set of site inputs;",
          "to filter and rank the technologies for a given site and check the resulting water quality against the Indian drinking-water standard IS 10500:2012 [10];",
          "to present the results in an interactive dashboard, and to test the model on representative island and inland scenarios."]:
    S += [P("&bull;&nbsp;&nbsp;" + t, ParagraphStyle("li", parent=body, leftIndent=0.7*cm, firstLineIndent=-0.4*cm, spaceAfter=2))]

# ---------------------------------------------------------------- III
S += [P("III. Literature Review", h1)]
S += [P("We started from the eight studies listed in Table I, which cover reverse osmosis, solar and renewable desalination, and the wider water-energy picture. We then added a few standard references for the thermodynamics and for the drinking-water limits.")]
lit = [["Ref.", "Focus", "Main finding", "Gap for our purpose"],
       ["[1] Kim et al., 2019", "Seawater RO energy", "Energy consumption is the major concern in SWRO plants and there is still room between real plants and the theoretical minimum.", "Little on small, remote plants where scale works against efficiency."],
       ["[2] Wang et al., 2019", "Solar-thermal desalination", "Potentially low-cost and sustainable without water or energy infrastructure, but cannot match PV-driven RO on energy efficiency.", "Cost, maintenance and applicability still need attention."],
       ["[3] Goosen et al., 2023", "Solar desalination", "Environmental, regulatory and economic factors are as important as the technology.", "Barriers to implementation."],
       ["[4] Cai et al., 2023", "Technology assessment", "Compares technical, environmental and economic aspects of desalination methods.", "Best technology varies with the site."],
       ["[5] Alawad et al., 2023", "Renewable desalination", "Renewable energy can reduce the energy and environmental burden.", "Depends on energy availability and compatibility with the process."],
       ["[6] Zolghadr-Asli et al., 2023", "Sustainable desalination", "Desalination can ease water scarcity, with limits.", "Environmental and social concerns."],
       ["[7] Prado de Nicolas et al., 2023", "Renewables with ZLD/MLD", "Renewable power can support minimal and zero liquid discharge desalination.", "Technology still developing."],
       ["[8] Shokri and Fard, 2023", "Water-energy nexus", "Links desalination to energy systems and economics.", "Integration and storage challenges."]]
S += [P("TABLE I. Summary of the reviewed studies", cap), table(lit, [3.3*cm, 2.9*cm, 5.6*cm, 4.4*cm]), Spacer(1, 6)]
S += [P("A. Reverse osmosis and its energy problem", h2)]
S += [P("RO is mature and widely deployed, and Kim et al. [1] focus on why its energy use stays well above the thermodynamic limit. Elimelech and Phillip [9] estimate that limit at roughly 1 kWh/m<super>3</super> for seawater at 50 % recovery, while whole plants, including intake and pretreatment, typically use several times more. Large plants get help from energy-recovery devices, which capture pressure from the brine stream. Small plants often cannot afford them, and that is exactly the situation for a small island: the smaller the plant, the higher the energy per cubic metre tends to be. We reflect this in our model by lowering energy-recovery efficiency for small capacities.")]
S += [P("B. Solar and renewable options", h2)]
S += [P("Solar-thermal systems are attractive because they need no electricity and can be very simple. Wang et al. [2] point out, however, that even a perfected solar-thermal still cannot beat PV-powered RO on energy efficiency, so its role is mainly niche, small-scale use where cost and simplicity matter more than performance. The broader reviews [3]-[7] agree that renewable energy can make desalination more sustainable, but they also stress practical obstacles: variable energy supply, storage, brine handling and cost. Shokri and Fard [8] make the link to the water-energy nexus explicit, which is why our tool treats the energy source as an input rather than an afterthought.")]
S += [P("C. Desalination in Lakshadweep", h2)]
S += [P("Lakshadweep is unusual because deep, cold water lies close to shore. That is what makes LTTD workable there: NIOT's Kavaratti plant draws cold water from a depth of around 500 m within a few hundred metres of the coast [12]. LTTD produces very pure distillate and has no membranes to replace, but it needs marine civil works (long intake pipelines) and is only sensible at plant sizes of around a hundred cubic metres per day or more. Its electricity use is mainly pumping, and reports say the operating plants run on diesel [13].")]
S += [P("D. What the literature leaves open", h2)]
S += [P("Most of the reviewed work compares technologies in general terms or at large scale. What we could not find is something a village panchayat or a project engineer could actually use: a way to enter one site's salinity, demand and power situation and get a first-cut ranking. That is the gap this project tries to fill, at the level of a screening tool.")]

# ---------------------------------------------------------------- IV
S += [P("IV. Methodology", h1)]
S += [P("A. System overview", h2)]
S += [P("The tool follows the pipeline shown in Fig. 1. Inputs are validated first (for example, a pH outside 6.5-8.5 is flagged and a feed already below 500 mg/L TDS needs no desalination). Each technology is then checked against feasibility filters, and those that pass are passed to the performance and cost model. Finally the options are ranked and shown in a dashboard.")]
S += [fig(R + "fig_architecture.png", 13.5*cm, "Fig. 1. Processing pipeline of the decision-support tool.")]
S += [P("B. Technologies and performance models", h2)]
S += [P("We modelled five options. For each we estimate specific energy consumption (SEC, in kWh per m<super>3</super> of product) and product TDS.")]
S += [P("<b>Reverse osmosis.</b> Feed osmotic pressure is taken as 0.77 bar per g/L of TDS. Recovery is 42 % for seawater (feed at or above 15 g/L) and falls from 80 % towards 50 % as brackish-water salinity rises. The operating pressure is the osmotic pressure of the concentrate plus a margin for fouling and losses. Hydraulic energy per m<super>3</super> of product is then")]
S += [P("SEC<sub>hyd</sub> = 0.02778 &middot; P &middot; f<sub>T</sub> / &eta; &middot; [ 1/r &minus; e &middot; (1&minus;r)/r ]", eq)]
S += [P("where P is pressure in bar, r is recovery, &eta; = 0.75 is pump efficiency, e is the energy-recovery efficiency (zero below 50 m<super>3</super>/day, 0.6 up to 200, 0.9 above) and f<sub>T</sub> is a mild temperature correction. Fixed allowances for intake, pretreatment and post-treatment (0.6 kWh/m<super>3</super> for seawater, 0.3 for brackish water) are added. Salt rejection is 99.5 % for seawater and 98.5 % for brackish membranes.")]
S += [P("<b>PV-powered RO.</b> Same process design as RO, but supplied by a solar array with water storage instead of batteries. Because the plant can only run during daylight, it must be larger, which we capture with an oversizing factor and an extra cost. The array is sized from daily energy need, peak sun hours and a performance ratio of 0.75.")]
S += [P("<b>Electrodialysis (ED).</b> Ions are moved through membranes by an electric field, so energy scales with the amount of salt removed rather than with water volume. We used SEC = 0.25 + 0.22 &middot; (removed salt in g/L), with 92 % removal in a single pass, and allowed ED only for feeds of 10 g/L or less.")]
S += [P("<b>LTTD.</b> Allowed only at island sites with seawater feed and demand of at least 50 m<super>3</super>/day. SEC is assumed to be 4 kWh/m<super>3</super> (mostly pumping) and product TDS is very low.")]
S += [P("<b>Basin solar still.</b> Productivity is taken as 3 L per m<super>2</super> per day at 5.5 peak sun hours, so the land needed is demand divided by productivity. No electricity is used. If the required area exceeds the land the user has, the still is ruled out.")]
S += [P("C. Cost, emissions and ranking", h2)]
S += [P("Cost of water is computed as a levelised cost:")]
S += [P("LCOW = [ C &middot; CRF + f<sub>om</sub> &middot; C ] / ( Q &middot; 330 ) + SEC &middot; &tau; + c<sub>cons</sub>", eq)]
S += [P("where C is capital cost, CRF the capital recovery factor (8 % discount rate, technology-specific life), f<sub>om</sub> the yearly operation and maintenance fraction, Q the daily demand, &tau; the electricity cost and c<sub>cons</sub> the consumables cost per m<super>3</super>. Capital cost follows a simple economy-of-scale rule (proportional to capacity raised to 0.8) with a small floor for tiny units. CO<sub>2</sub> is computed from SEC and an emission factor for the power source (0.71 kg/kWh grid, 0.90 kg/kWh diesel, zero for solar).")]
S += [P("An option is dropped if it is not applicable (salinity range, site type, power, land) or if the estimated product TDS exceeds the BIS acceptable limit of 500 mg/L [10]. The remaining options get a weighted score from min-max normalised cost (weight 0.4), energy use (0.2), ease of operation and maintenance (0.2) and CO<sub>2</sub> (0.2). The weights can be changed in the dashboard.")]
assump = [["Parameter", "Value used", "Parameter", "Value used"],
          ["Capex, seawater RO (per m<super>3</super>/d at 100 m<super>3</super>/d)", "INR 1.6 lakh", "Grid / diesel electricity", "INR 7 / 20 per kWh"],
          ["Capex, brackish RO", "INR 0.7 lakh", "PV array cost", "INR 55,000 per kWp"],
          ["Capex, ED", "INR 1.1 lakh", "Solar still cost", "INR 4,500 per m<super>2</super>"],
          ["Capex, LTTD", "INR 4.0 lakh", "Discount rate / operating days", "8 % / 330 per year"],
          ["Plant life RO, ED, LTTD, still", "15, 15, 20, 8 years", "Consumables RO, ED, LTTD", "INR 6, 5, 2 per m<super>3</super>"]]
S += [P("TABLE II. Main model assumptions (INR = Indian rupees; all values are assumed, see Section VII)", cap), table(assump, [5.3*cm, 3.0*cm, 4.5*cm, 3.4*cm]), Spacer(1, 6)]

# ---------------------------------------------------------------- V
S += [P("V. Implementation", h1)]
S += [P("The tool is written in Python 3. NumPy and Pandas handle the calculations and tables, Matplotlib produces the figures used in this paper, and Streamlit provides the interactive dashboard. The model itself lives in one module (<font face='Courier'>desal_model.py</font>) so that the same code drives the dashboard, the scenario runs and the sensitivity studies. A separate script (<font face='Courier'>run_analysis.py</font>) reproduces every table and figure in Section VI. The dashboard has a sidebar for the inputs and ranking weights, and shows a ranked table, a feed-versus-product salinity chart and a cost comparison. The code and documentation are maintained in the project's GitHub repository (github.com/bhagya0028/PRJ_195). The whole thing runs on an ordinary laptop with 4 GB of RAM, which was one of our requirements.")]

# ---------------------------------------------------------------- VI
S += [P("VI. Results and Discussion", h1)]
S += [P("We defined six scenarios (Table III). S1 and S2 are island cases with seawater feed on diesel power; S3 and S4 are inland grid-connected wells; S5 is an off-grid inland village; S6 is a single household that only needs drinking and cooking water.")]
def best(sc):
    d = df[(df.scenario.str.startswith(sc)) & (df.feasible)].sort_values("score", ascending=False)
    return d
rows = [["Scen.", "Feed TDS (mg/L)", "Demand (m<super>3</super>/d)", "Power", "Ranked options (best first)", "Best option: cost (INR/m<super>3</super>), SEC (kWh/m<super>3</super>)"]]
info = {"S1": ("35,000", "100", "Diesel"), "S2": ("35,000", "10", "Diesel"), "S3": ("2,500", "20", "Grid"),
        "S4": ("8,000", "20", "Grid"), "S5": ("4,000", "5", "None"), "S6": ("3,000", "0.03", "None")}
tn = {"RO": "RO", "PVRO": "PV-RO", "ED": "ED", "LTTD": "LTTD", "STILL": "Still"}
for sc in ["S1", "S2", "S3", "S4", "S5", "S6"]:
    b = best(sc); top = b.iloc[0]
    rows.append([sc, *info[sc], " &gt; ".join(tn[t] for t in b.tech), f"{tn[top.tech]}: {top.lcow:.0f}, {top.sec:.2f}"])
S += [P("TABLE III. Scenario results (default weights)", cap), table(rows, [1.2*cm, 2.0*cm, 2.0*cm, 1.6*cm, 4.2*cm, 5.4*cm]), Spacer(1, 6)]
S += [P("A. Island scenarios", h2)]
S += [P(f"In S1 (a Kavaratti-sized 100 m<super>3</super>/day demand) all three of RO, PV-RO and LTTD were feasible. RO ranked first at INR {s1.lcow:.0f}/m<super>3</super> and {s1.sec:.2f} kWh/m<super>3</super>, PV-RO cost about INR {pv1.lcow:.0f}/m<super>3</super> and LTTD about INR {lt1.lcow:.0f}/m<super>3</super> (Fig. 2). Close to half of the RO figure is electricity: at INR 20/kWh diesel power, the energy term alone is around INR {s1.sec*20:.0f}/m<super>3</super>. That is why the picture changes when electricity is expensive. Fig. 3 shows that PV-RO, whose cost does not depend on the electricity price, becomes cheaper than diesel-powered RO once electricity passes roughly INR {facts['cross_pv_tariff']:.0f}/kWh in our model. It also removes the CO<sub>2</sub> from generation, about {s1.co2:.1f} kg per m<super>3</super> in the RO case. Since diesel on the islands has to be shipped in, its true cost may be higher than the figure we assumed, and that would favour solar even more.")]
S += [P(f"The LTTD result needs careful reading. Under our assumed capital cost (INR 4 lakh per m<super>3</super>/day, driven by the deep-water pipeline) and 4 kWh/m<super>3</super> energy use, LTTD was the most expensive of the three. Its cost would only match RO if its capital cost were about {facts['lttd_breakeven_capex_factor']*100:.0f} % of our assumed value. We did not have plant-level cost data, so this is not a finding that LTTD is a poor technology. It is a reminder that LTTD's case rests on things our model treats crudely, such as its long life, absence of membranes and very pure output, and that real NIOT figures should replace our assumptions. In S2 (10 m<super>3</super>/day) LTTD was ruled out entirely because it is not viable at that scale, and RO cost rose to INR {s2.lcow:.0f}/m<super>3</super> partly because small plants lose the benefit of energy recovery and partly because of the weaker economy of scale.")]
S += [fig(R + "fig_lcow_scenarios.png", 15.2*cm, "Fig. 2. Estimated cost of water by scenario and technology (log scale). Missing bars mean the option was ruled out for that scenario.")]
S += [P("B. Inland scenarios", h2)]
S += [P(f"For the 2,500 mg/L borewell (S3), RO cost about INR {s3.lcow:.0f}/m<super>3</super> at {s3.sec:.2f} kWh/m<super>3</super>, and ED used less energy ({ed3.sec:.2f} kWh/m<super>3</super>) but cost more (INR {ed3.lcow:.0f}/m<super>3</super>) because of its higher assumed capital cost. With the default weights, ED's lower energy and CO<sub>2</sub> pushed it just ahead; with a cost-only ranking RO came first. This is a good example of why the weights are adjustable. Fig. 4 shows energy against feed salinity: ED needs less energy at low salinity, the two lines cross at roughly 5 g/L, and above that RO is better. ED also has a quality limit. With a single pass removing 92 % of the salt, the product exceeds 500 mg/L once the feed is above about 6.25 g/L, so at 8,000 mg/L (S4) ED was filtered out and RO was the only grid-powered option.")]
S += [P(f"S5 has no grid connection. Here PV-RO was the only feasible technology. A solar still was ruled out because 5 m<super>3</super>/day would need about 1,700 m<super>2</super> of still area. The estimated cost was INR {pv5.lcow:.0f}/m<super>3</super>, a good deal higher than grid RO in S3 and S4, which is the price of solar equipment and storage. Finally, the household case (S6) is the one place where a basin still is competitive with the others. Its cost is high per cubic metre, but for 30 litres a day it needs only about 10 m<super>2</super>, has no moving parts and needs no power. We regard S6 as the least reliable part of the model, since costs of very small units are poorly captured by a scaling rule.")]
two = Table([[Image(R + "fig_tariff_sensitivity.png", width=7.6*cm, height=7.6*cm*0.735), Image(R + "fig_sec_vs_tds.png", width=7.6*cm, height=7.6*cm*0.735)],
             [P("Fig. 3. Sensitivity of S1 to the electricity price.", cap), P("Fig. 4. Specific energy of RO and ED against feed salinity (inland case, 20 m<super>3</super>/day).", cap)]],
            colWidths=[8.1*cm, 8.1*cm])
S += [KeepTogether([two])]
S += [P("C. Discussion", h2)]
S += [P("Three patterns stand out. First, energy price and power availability matter more than the technology brand. Where reliable cheap power exists, RO is hard to beat; where power is expensive or absent, solar-powered options win despite higher upfront cost. Second, salinity decides which technologies are even eligible: ED only makes sense for brackish water, and LTTD only for seawater at a certain scale. Third, quality limits act as a hard filter. It is easy to look only at cost and forget that a cheap option may not deliver water below the 500 mg/L acceptable limit [10]. We should add that IS 10500 allows up to 2,000 mg/L when no alternative source exists, and WHO [11] notes that taste becomes objectionable above about 1,000 mg/L, so a cautious user might relax the filter for emergency supply, but we used the stricter acceptable limit throughout.")]
S += [P("These conclusions agree with the direction of the literature: Wang et al. [2] argue that solar-thermal methods are a niche choice next to PV-RO, and the renewable-energy reviews [3]-[7] emphasise that the energy source is central. What our tool adds is a way to see that effect for a specific site.")]

# ---------------------------------------------------------------- VII
S += [P("VII. Limitations", h1)]
S += [P("The most important limitation is that the model is not calibrated against real plants. Capital costs, consumables, LTTD energy use, still productivity and the electricity prices are assumptions we chose from typical ranges, and different but equally reasonable values could change some rankings, particularly for LTTD and for ED versus RO. The energy model treats each technology with a single formula and ignores things like membrane ageing, seasonal feed changes and detailed pretreatment needs. Brine disposal is not costed, although it is a real issue inland where there is no sea to discharge into [7]. The ease-of-maintenance scores are our own judgement. Finally, we only screen individual technologies and do not model hybrids such as RO with ED or solar-assisted LTTD. For these reasons the output should be used to shortlist options, not to size or price a plant.")]

# ---------------------------------------------------------------- VIII
S += [P("VIII. Conclusion and Future Work", h1)]
S += [P("We reviewed recent work on low-cost and renewable desalination and built a Python and Streamlit tool that screens five technologies for a given saline-water site. In six scenarios, conventional RO was the cheapest option wherever reliable power was available, ED was competitive only for low-salinity brackish water, PV-RO became the practical choice when power was absent or very expensive, LTTD was limited to island-scale seawater plants, and solar stills made sense only at household scale. The main value of the tool is that it makes these trade-offs visible from a handful of inputs, and that it is easy to change when better data become available.")]
S += [P("Future work includes replacing our assumed costs with real quotations and NIOT plant data, adding brine management and hybrid systems, using measured borewell data from state groundwater agencies, and doing a proper sensitivity and uncertainty analysis. A pilot comparison against a small physical RO or solar-still unit would show how far the model's numbers are from reality.")]

S += [P("Acknowledgment", h1), P("The project team thanks the School of Computer Science and Engineering, Presidency University, for guidance and support during this mini project.")]

# ---------------------------------------------------------------- refs
S += [P("References", h1)]
refs = [
 "J. Kim <i>et al.</i>, &ldquo;A comprehensive review of energy consumption of seawater reverse osmosis desalination plants,&rdquo; <i>Applied Energy</i>, vol. 254, p. 113652, 2019. doi:10.1016/j.apenergy.2019.113652",
 "Z. Wang, T. Horseman, A. P. Straub, N. Y. Yip, D. Li, M. Elimelech and S. Lin, &ldquo;Pathways and challenges for efficient solar-thermal desalination,&rdquo; <i>Science Advances</i>, vol. 5, no. 7, eaax0763, 2019. doi:10.1126/sciadv.aax0763",
 "M. Goosen, H. Mahmoudi, Y. Alyousef and N. Ghaffour, &ldquo;Solar desalination: A review of recent developments in environmental, regulatory and economic issues,&rdquo; <i>Solar Compass</i>, vol. 5, p. 100034, 2023. doi:10.1016/j.solcom.2023.100034",
 "Y. Cai, J. Wu, S. Q. Shi, J. Li and K.-H. Kim, &ldquo;Advances in desalination technology and its environmental and economic assessment,&rdquo; <i>Journal of Cleaner Production</i>, vol. 397, p. 136498, 2023. doi:10.1016/j.jclepro.2023.136498",
 "S. M. Alawad, R. Ben Mansour, F. A. Al-Sulaiman and S. Rehman, &ldquo;Renewable energy systems for water desalination applications: A comprehensive review,&rdquo; <i>Energy Conversion and Management</i>, vol. 286, p. 117035, 2023. doi:10.1016/j.enconman.2023.117035",
 "B. Zolghadr-Asli, N. McIntyre, S. Djordjevic, R. Farmani, L. Pagliero, V. Mart&iacute;nez-Alvarez and J. F. Maestre-Valero, &ldquo;A review of limitations and potentials of desalination as a sustainable source of water,&rdquo; <i>Environmental Science and Pollution Research</i>, vol. 30, pp. 118161&ndash;118174, 2023. doi:10.1007/s11356-023-30662-x",
 "A. Prado de Nicol&aacute;s, &Aacute;. Molina-Garc&iacute;a, J. T. Garc&iacute;a-Bermejo and F. Vera-Garc&iacute;a, &ldquo;Desalination, minimal and zero liquid discharge powered by renewable energy sources: Current status and future perspectives,&rdquo; <i>Renewable and Sustainable Energy Reviews</i>, vol. 187, p. 113733, 2023. doi:10.1016/j.rser.2023.113733",
 "A. Shokri and M. Sanavi Fard, &ldquo;Water-energy nexus: Cutting edge water desalination technologies and hybridized renewable-assisted systems; challenges and future roadmaps,&rdquo; <i>Sustainable Energy Technologies and Assessments</i>, vol. 57, p. 103173, 2023. doi:10.1016/j.seta.2023.103173",
 "M. Elimelech and W. A. Phillip, &ldquo;The future of seawater desalination: Energy, technology, and the environment,&rdquo; <i>Science</i>, vol. 333, pp. 712&ndash;717, 2011.",
 "Bureau of Indian Standards, <i>IS 10500:2012 Drinking Water &ndash; Specification (Second Revision)</i>, New Delhi, 2012.",
 "World Health Organization, <i>Guidelines for Drinking-water Quality</i>, 4th ed. incorporating the first addendum, Geneva, 2017.",
 "Government of India, Ministry of Earth Sciences, reply to Lok Sabha Starred Question No. 77, 8 July 2009 (NIOT LTTD plant at Kavaratti).",
 "&ldquo;Green and self-powered desalination plant in Lakshadweep,&rdquo; Drishti IAS, 17 March 2023 [Online]. Available: drishtiias.com",
]
for i, r in enumerate(refs, 1):
    S += [P(f"[{i}]&nbsp;&nbsp;{r}", ref)]

def footer(c, d):
    c.saveState(); c.setFont("Times-Roman", 9); c.drawCentredString(A4[0] / 2, 1.2 * cm, str(d.page)); c.restoreState()

import os as _os
_pdf_path = _os.path.join("results", "PRJ_195_Draft_Research_Paper.pdf")
doc = BaseDocTemplate(_pdf_path, pagesize=A4, leftMargin=2.2*cm, rightMargin=2.2*cm,
                      topMargin=2.0*cm, bottomMargin=2.0*cm,
                      title="Screening Low-Cost Desalination Options for Lakshadweep and Inland Saline Water Sources",
                      author="PRJ_195 Project Team, Presidency University")
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")], onPage=footer)])
doc.build(S)
print("built")
