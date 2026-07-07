import json
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

A=json.load(open('outputs/analysis_results.json')); R=json.load(open('outputs/reallocation_results.json'))
LT={d['key']:d for d in R['league_table']}; order=[d['key'] for d in R['league_table']]
NAVY=RGBColor(0x1f,0x3a,0x5f); TEAL=RGBColor(0x2a,0x9d,0x8f); GREY=RGBColor(0x55,0x55,0x55); ORANGE=RGBColor(0xc0,0x50,0x2a)
doc=Document()
st=doc.styles['Normal']; st.font.name='Arial'; st.font.size=Pt(11)
st.element.rPr.rFonts.set(qn('w:eastAsia'),'Arial')
for i in range(1,4):
    h=doc.styles[f'Heading {i}']; h.font.name='Arial'; h.font.color.rgb=NAVY
    h.font.size=Pt(16 if i==1 else 13 if i==2 else 11.5); h.font.bold=True

def para(text,size=11,color=None,bold=False,italic=False,align=None,after=6,before=0):
    p=doc.add_paragraph(); r=p.add_run(text); r.font.size=Pt(size); r.font.bold=bold; r.font.italic=italic
    if color: r.font.color.rgb=color
    if align: p.alignment=align
    p.paragraph_format.space_after=Pt(after); p.paragraph_format.space_before=Pt(before)
    return p
def runs(parts,after=6):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(after)
    for t,b in parts:
        r=p.add_run(t); r.font.size=Pt(11); r.font.bold=b
    return p
def shade(cell,hexc):
    tcPr=cell._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),hexc); tcPr.append(sh)
def fig(path,w=6.2,cap=None):
    doc.add_picture(path,width=Inches(w))
    doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
    if cap: para(cap,9,GREY,italic=True,align=WD_ALIGN_PARAGRAPH.CENTER,after=10)
def coef(m,k):
    d=A[m]['coefs'][k]; return d
def fmt(d): return f"{d['coef']:+.2f} (95% CI {d['ci_lo']:+.2f} to {d['ci_hi']:+.2f}; p={d['p']:.3f})"

# ---------- TITLE ----------
para("Data-Driven Optimisation of a Social Program",20,NAVY,bold=True,after=2)
para("Which components of India's maternal & child-health programme drive immunisation and nutrition outcomes — and how to reallocate for maximum return per rupee",13,TEAL,bold=True,after=8)
para("Evaluation report • NFHS-5 (2019–21), 117 districts across 17 states • Challenge 5.3, Analytics & Insights track",10,GREY,italic=True,after=2)
para("Methods: multivariable OLS with region/state fixed effects and HC1 robust inference; first-difference (NFHS-4→NFHS-5) design. Prepared with the J-PAL/IPA empirical playbook.",10,GREY,italic=True,after=10)
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(6)
pPr=p._p.get_or_add_pPr(); pbdr=OxmlElement('w:pBdr'); bot=OxmlElement('w:bottom')
bot.set(qn('w:val'),'single'); bot.set(qn('w:sz'),'12'); bot.set(qn('w:color'),'2A9D8F'); pbdr.append(bot); pPr.append(pbdr)

# ---------- EXEC SUMMARY ----------
doc.add_heading("Executive summary",1)
para("Indian health programmes bundle many interventions — antenatal care, iron-folic-acid (IFA) supplementation, "
     "institutional-delivery incentives, ASHA home visits, immunisation camps — but rarely test which component is "
     "actually doing the work. Using publicly available NFHS-5 district data for 117 districts across 17 states, this "
     "evaluation isolates the intervention components most strongly associated with two outcomes: full child "
     "immunisation (a proximal service outcome) and child stunting (a distal nutrition outcome).", after=6)
runs([("The consistent finding across three specifications is that repeated skilled contact is the active ingredient. ",True),
      ("Tetanus/ANC-linked immunisation contact, postnatal home visits, and — in the strongest (first-difference) design — "
       "public institutional delivery are the components robustly linked to higher immunisation. Two of the largest current "
       "budget lines, standalone IFA supplementation and near-universal MCP-card registration, show effectively zero "
       "marginal association.",False)])
runs([("Reallocation result: ",True),
      (f"shifting ~18% of the modelled MCH budget from these zero-return line items to the highest return-per-rupee "
       f"contact levers is projected to raise full immunisation from {R['base_imm']:.1f}% to {R['newimm']:.1f}% "
       f"(+{R['imm_gain']:.1f} percentage points; 95% CI +{R['ci_lo']:.1f} to +{R['ci_hi']:.1f}), a "
       f"{R['rel_unimm_red']:.0f}% reduction in the share of un-immunised children — clearing the challenge's ≥15% "
       f"target at constant budget.",False)])
para("Causal caveat, stated up front: these are associations from observational data. The first-difference design removes "
     "fixed district confounders but not time-varying ones; the reallocation projection is a decision-prioritisation tool "
     "and an upper bound to be confirmed by a pilot, not a guaranteed return.",10,ORANGE,italic=True,after=8)

# ---------- 1 PROGRAM & DATA ----------
doc.add_heading("1. Programme and data",1)
para("Programme. India's Reproductive, Maternal, Newborn, Child and Adolescent Health (RMNCH+A) framework under the "
     "National Health Mission delivers a bundle of components through a common front line (ANMs, ASHAs, anganwadi "
     "workers, and public facilities): antenatal care and ANM camps, tetanus protection, IFA and Vitamin-A "
     "supplementation, the Janani Suraksha Yojana (JSY) institutional-delivery incentive, home-based newborn care "
     "(HBNC), and routine immunisation. This is exactly the 'many interventions, unclear attribution' problem the "
     "challenge describes.")
para("Data. The National Family Health Survey round 5 (NFHS-5, 2019–21) publishes 104 standardised indicators per "
     "district. We compiled machine-readable district factsheets for 117 districts spanning 17 states and every major "
     "region — high-burden eastern states (Bihar, West Bengal), the north-east (Assam, Meghalaya, Nagaland, Manipur, "
     "Mizoram, Tripura, Sikkim), the south (Kerala, Karnataka, Andhra Pradesh, Telangana), the west (Gujarat, "
     "Maharashtra) and the north (Himachal Pradesh, Jammu & Kashmir). Because each district also carries its NFHS-4 "
     "(2015-16) value, the data support both a cross-sectional and a change-over-time (first-difference) design.")
runs([("Outcome variation is wide and real, ",True),
      (f"which is what makes attribution possible: full immunisation ranges {A['descriptives']['full_immun_5']['min']:.0f}–"
       f"{A['descriptives']['full_immun_5']['max']:.0f}% (mean {A['descriptives']['full_immun_5']['mean']:.0f}%) and "
       f"stunting {A['descriptives']['stunted_5']['min']:.0f}–{A['descriptives']['stunted_5']['max']:.0f}% "
       f"(mean {A['descriptives']['stunted_5']['mean']:.0f}%) across districts.",False)])
para("Representativeness caveat: this is a purposive 117-district subset, not a random sample of all ~700 districts, and "
     "the north-east is over-represented. The template is built to run unchanged on the full district file (see §9).",10,GREY,italic=True)

# ---------- 2 OUTCOMES & INTERVENTIONS ----------
doc.add_heading("2. Outcomes and interventions",1)
runs([("Which outcomes matter? ",True),
      ("Following the J-PAL/IPA playbook we separate a proximal outcome that the programme can move quickly — full "
       "immunisation of children 12–23 months — from a distal outcome that reflects cumulative investment and is harder "
       "to shift — child stunting (height-for-age) under five. Reporting both guards against optimising a service metric "
       "that doesn't translate into health.",False)])
para("Intervention components evaluated (all measured as district coverage %): 4+ antenatal visits; early (first-"
     "trimester) ANC; IFA for 100+ days; public institutional delivery; MCP-card registration; postnatal care for the "
     "mother; tetanus protection; Vitamin-A; and adequate infant diet. Confounders held constant: female schooling "
     "(10+ years), improved sanitation, clean cooking fuel (a wealth proxy) and the share of population under 15.")

# ---------- 3 METHOD ----------
doc.add_heading("3. Statistical method",1)
para("We estimate three complementary specifications, each with heteroskedasticity-consistent (HC1) robust standard "
     "errors, and read them together rather than trusting any single one:")
runs([("(a) Cross-sectional OLS with region fixed effects. ",True),
      ("Each outcome is regressed on all nine intervention components plus confounders, with region dummies absorbing "
       "broad geographic differences. Predictors are standardised (z-scores) so coefficients are directly comparable "
       "effect sizes in standard-deviation units.",False)])
runs([("(b) State fixed-effects robustness. ",True),
      ("Replacing region with state dummies exploits only within-state, across-district variation, absorbing every "
       "state-level programme and administrative difference.",False)])
runs([("(c) First-difference (change) design. ",True),
      ("We regress the NFHS-4→NFHS-5 change in immunisation on the change in each intervention's coverage. Differencing "
       "removes every time-invariant district confounder (geography, baseline governance, culture), giving the most "
       "defensible — though still not experimental — evidence and a difference-in-differences flavour.",False)])
runs([("Correlation vs causation. ",True),
      ("None of these designs is randomised, so we interpret coefficients as associations. The first-difference estimate "
       "is closest to causal because it nets out fixed confounders; we flag the tetanus/immunisation link as partly "
       "mechanical (tetanus dosing shares the same schedule and contact as routine immunisation) and discount it by 50% "
       "in the reallocation model.",False)])

# ---------- 4 RESULTS ----------
doc.add_heading("4. Results: which components drive outcomes",1)
doc.add_heading("4.1 Immunisation",2)
tt1=fmt(coef('model1_immun_std','tt_protect_5'))
para(f"In the adjusted, standardised model (n=103, R²={A['model1_immun_std']['r2']:.2f}), tetanus/ANC-linked contact is "
     f"the single component significantly associated with higher full immunisation: a one-SD increase predicts "
     f"{tt1} SD higher immunisation. No other individual component is statistically distinguishable from zero once the "
     f"others and geography are controlled — a signal that the components are correlated and that contact intensity, "
     f"not any single input, is what varies.")
fig('figures/fig1_forest_immun.png',6.3,"Figure 1. Standardised effect of each intervention on full immunisation (region fixed effects, HC1 95% CIs). "
    "Only tetanus/ANC-immunisation contact is individually significant; others overlap zero.")
pnc=fmt(coef('model3b_immun_stateFE','pnc_mother_5'))
para(f"The state fixed-effects model (R²={A['model3b_immun_stateFE']['r2']:.2f}) sharpens the picture: within states, "
     f"postnatal care ({pnc}) and tetanus contact both become significant, alongside improved sanitation — all markers "
     f"of a functioning last-mile contact system.")
idel=fmt(coef('model4_change_immun','d_inst_birth_pub'))
vita=fmt(coef('model4_change_immun','d_vit_a')); mcp=fmt(coef('model4_change_immun','d_mcp_card'))
para(f"The first-difference design provides the strongest evidence. Districts that expanded public institutional "
     f"delivery between NFHS-4 and NFHS-5 saw the largest immunisation gains among the actionable levers "
     f"(Δ coefficient {idel}). Vitamin-A/VHND outreach was directionally positive but not individually significant in "
     f"this model ({vita}), while the change in MCP-card registration was significantly negative ({mcp}) — consistent "
     f"with registration being near-saturated and no longer a marginal lever.")
fig('figures/fig5_change_scatter.png',5.2,"Figure 2. First-difference evidence: districts that expanded public institutional delivery "
    "saw larger immunisation gains (slope +0.46 pp, p=0.017).")
doc.add_heading("4.2 Stunting (nutrition)",2)
ea=fmt(coef('model2_stunt_std','anc_1tri_5')); pu=fmt(coef('model2_stunt_std','pop_under15_5'))
para(f"For the distal nutrition outcome, early (first-trimester) ANC is the standout intervention correlate of lower "
     f"stunting ({ea}, standardised) — plausibly because early contact starts supplementation, monitoring and "
     f"counselling sooner. The strongest single predictor overall is demographic rather than programmatic: a younger "
     f"population structure ({pu}) tracks higher stunting, underlining that nutrition is shaped heavily by factors "
     f"outside the health system's short-run control.")
fig('figures/fig2_bivariate.png',6.3,"Figure 3. Unadjusted correlations of each component with immunisation (teal) and stunting (orange), "
    "with 95% CIs. Directionally consistent, but note these are before confounder adjustment.")

# ---------- 5 CONFOUNDERS ----------
doc.add_heading("5. Confounders and threats to validity",1)
para("Three threats dominate. First, omitted socioeconomic confounding: richer, better-educated districts have both "
     "higher coverage and better outcomes. We hold female schooling, sanitation, clean fuel and demographics constant, "
     "and the fixed-effects/first-difference designs absorb much of the rest. Second, reverse causation and simultaneity: "
     "well-run districts deliver several components at once, so a single component's coefficient partly proxies general "
     "system strength — which is precisely why no single cross-sectional coefficient except tetanus survives adjustment. "
     "Third, mechanical overlap: tetanus protection is delivered through the same schedule as immunisation, so its large "
     "coefficient is partly definitional; we discount it 50% before costing.")

# ---------- 6 SMALLEST DEFENSIBLE CLAIM ----------
doc.add_heading("6. The smallest defensible claim",1)
para("Stripping away everything the data cannot support, the defensible claim is narrow but decision-relevant:",after=4)
runs([("Across Indian districts, the maternal-and-child-health components associated with better child immunisation are "
       "those involving repeated skilled contact — antenatal/tetanus contact, public institutional delivery and "
       "postnatal home visits — whereas standalone supplementation coverage and near-universal registration show no "
       "measurable marginal association. The institutional-delivery link is corroborated by a within-district "
       "change design; the others are cross-sectional associations only.",False)])
para("We do not claim these are proven causal effects, nor that the point estimates equal the return from scaling any "
     "one component. We claim only that the evidence is strong enough to re-prioritise spending toward contact-intensive "
     "components and to test that reallocation.",10,GREY,italic=True)

# ---------- 7 COST-EFFECTIVENESS ----------
doc.add_heading("7. Cost-effectiveness: return per rupee",1)
para("We combine the first-difference effect sizes with per-beneficiary unit costs from published NHM norms to rank "
     "components by immunisation return per rupee. Costs: JSY ₹1,400 (mother) + up to ₹600 (ASHA) per institutional "
     "delivery; HBNC ₹250 per newborn; cost per fully immunised child ≈ ₹1,440 (2012); IFA course ₹20–40; VHND/Vitamin-A "
     "and ANM-camp delivery costed at order-of-magnitude NHM levels.")
# league table
cols=["Component (programme vehicle)","Effect (pp immun / pp coverage)","Cost ₹/beneficiary","Return per ₹ (×10⁻⁵)","Signal"]
t=doc.add_table(rows=1,cols=len(cols)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
for j,h in enumerate(cols):
    c=t.rows[0].cells[j]; c.text=''; rr=c.paragraphs[0].add_run(h); rr.font.bold=True; rr.font.size=Pt(9); rr.font.color.rgb=RGBColor(0xff,0xff,0xff); shade(c,'1F3A5F')
for k in order:
    d=LT[k]; row=t.add_row().cells
    vals=[f"{d['lever']}", f"{d['eff']:+.3f}", f"₹{d['cost']:,}", f"{d['roi_1e5']:.1f}",
          "sig." if d['p']<0.05 else ("border." if d['p']<0.10 else "ns")]
    for j,v in enumerate(vals):
        row[j].text=''; rr=row[j].paragraphs[0].add_run(v); rr.font.size=Pt(9)
        if k in set(R['fund']): shade(row[j],'E8F5F2')
para("Shaded rows are the top-return contact levers selected for reallocation. IFA and registration sit at the bottom "
     "with ~zero measurable return.",9,GREY,italic=True,before=2)
fig('figures/fig3_league.png',6.2,"Figure 4. Cost-effectiveness league table: immunisation gain per rupee (effect ÷ unit cost).")

# ---------- 8 REALLOCATION ----------
doc.add_heading("8. Reallocation strategy",1)
d=R['detail']
para(f"Strategy (constant budget). Defund the two zero-return line items — standalone IFA supplementation and MCP-card "
     f"registration — plus surplus standalone ANC, and redirect the funds (~18% of the modelled MCH envelope, "
     f"≈₹{R['cost_needed']:,.0f} per 1,000 eligible children) to the three highest return-per-rupee contact levers. Each "
     f"funded lever is raised only from the district median to the level the current upper quartile already achieves — an "
     f"empirically demonstrated, not hypothetical, target.")
cols=["Redirect funds to","Coverage lift (median→P75)","Projected immunisation gain"]
t=doc.add_table(rows=1,cols=3); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
for j,h in enumerate(cols):
    c=t.rows[0].cells[j]; c.text=''; rr=c.paragraphs[0].add_run(h); rr.font.bold=True; rr.font.size=Pt(9); rr.font.color.rgb=RGBColor(0xff,0xff,0xff); shade(c,'2A9D8F')
labels={'tt':'Tetanus / ANC-immunisation contact','vita':'Vitamin A / VHND outreach','pnc':'Postnatal home visits (HBNC)'}
for k in ['tt','vita','pnc']:
    row=t.add_row().cells
    for j,v in enumerate([labels[k],f"+{d[k]['dcov']} pp",f"+{d[k]['imm']} pp"]):
        row[j].text=''; rr=row[j].paragraphs[0].add_run(v); rr.font.size=Pt(9)
row=t.add_row().cells
for j,v in enumerate(["TOTAL projected gain","",f"+{R['imm_gain']:.1f} pp (95% CI +{R['ci_lo']:.1f} to +{R['ci_hi']:.1f})"]):
    row[j].text=''; rr=row[j].paragraphs[0].add_run(v); rr.font.size=Pt(9); rr.font.bold=True; shade(row[j],'EEF2F6')
runs([("Projected impact. ",True),
      (f"Full immunisation rises from {R['base_imm']:.1f}% to {R['newimm']:.1f}% (+{R['imm_gain']:.1f} pp), cutting the "
       f"un-immunised share by {R['rel_unimm_red']:.0f}% — above the ≥15% success threshold — at no extra cost. The 95% "
       f"confidence interval (+{R['ci_lo']:.1f} to +{R['ci_hi']:.1f} pp) is wide: the central estimate comfortably clears "
       f"the target, but the lower bound is modest, so we present this as a projection to be confirmed by a staged "
       f"rollout with monitoring.",False)],after=6)
fig('figures/fig4_reallocation.png',4.9,"Figure 5. Projected full-immunisation coverage before and after an 18% budget reallocation, with 95% CI.")

# ---------- 9 LIMITATIONS + TEMPLATE ----------
doc.add_heading("9. Limitations and how to reuse this template",1)
para("Limitations. (1) Observational data — associations, not proven causal effects. (2) A purposive 117-district "
     "sample with north-eastern over-representation limits external validity. (3) Unit costs are national NHM norms, not "
     "district actuals. (4) The reallocation assumes marginal returns approximate the estimated associations over a "
     "modest 15–20% shift, and that coverage can be bought roughly linearly up to the upper-quartile ceiling.")
para("Reusability. Every step is scripted and self-contained: a parser (district factsheets → tidy panel), a numpy-only "
     "regression engine (OLS + HC1 + exact Student-t inference, no statsmodels dependency), and an Excel model whose "
     "blue input cells accept any programme's own effect sizes and unit costs and recompute the reallocation and its CI "
     "automatically. An NGO or State PMU can drop in the full district file, or their own programme MIS, and reproduce "
     "the league table and reallocation for their context.")

# ---------- REFERENCES ----------
doc.add_heading("Data sources and references",1)
refs=[
 "NFHS-5 (2019–21) district factsheets, IIPS / MoHFW — via pratapvardhan/NFHS-5 machine-readable CSVs (source: rchiips.org/nfhs). Licensed CC BY 4.0.",
 "Janani Suraksha Yojana incentive norms (₹1,400 mother + ₹600 ASHA, rural) — National Health Mission, nhm.gov.in.",
 "Home-Based Newborn Care operational guidelines (ASHA ₹250/newborn, 2014) — National Health Mission.",
 "Prinja et al., cost per fully immunised child ≈ ₹1,440 (2012) — Indian Journal of Medical Research; Univ. immunisation cost studies (Health Policy & Planning, 2022).",
 "J-PAL South Asia evaluations and the J-PAL/IPA empirical playbook; 3ie evidence gap maps.",
 "Banerjee/Duflo & Pratham, Teaching at the Right Level (TaRL) — evidence that targeted reallocation yields disproportionate gains.",
]
for x in refs:
    p=doc.add_paragraph(style='List Bullet'); r=p.add_run(x); r.font.size=Pt(9.5)

# footer page numbers
sec=doc.sections[0]; ftr=sec.footer; fp=ftr.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
run=fp.add_run("Data-Driven Optimisation of a Social Program — Evaluation Report   |   Page "); run.font.size=Pt(8); run.font.color.rgb=GREY
fld1=OxmlElement('w:fldSimple'); fld1.set(qn('w:instr'),'PAGE'); fp._p.append(fld1)

doc.save('reports/Evaluation_Report.docx')
print("Report saved")
