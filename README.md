# Data-Driven Optimisation of a Social Program

**Which components of India's maternal & child-health programme actually drive immunisation and nutrition outcomes — and how to reallocate the budget for maximum return per rupee.**

A reproducible statistical evaluation of India's bundled RMNCH+A / immunisation programme using **NFHS-5** district data, built with the **J-PAL / IPA empirical playbook**. Produced for Challenge 5.3 (Analytics & Insights).

---

## 🔑 Headline result

Across **117 districts in 17 states**, the interventions robustly linked to higher child immunisation are the ones involving **repeated skilled contact** — antenatal/tetanus contact, postnatal home visits, and (strongest in a first-difference design) **public institutional delivery**. Two of the largest current budget lines — standalone IFA supplementation and near-universal MCP-card registration — show **≈ zero marginal association**.

> **Reallocation:** shifting **~18 % of the MCH budget** from the zero-return line items to the top return-per-rupee contact levers is projected to raise full immunisation **75.5 % → 80.6 %** (**+5.1 pp; 95 % CI +0.6 to +9.6**), a **21 % cut in the un-immunised share** — clearing the challenge's **≥15 %** target **at constant budget**.

These are **associations from observational data, not proven causal effects** (see *Limitations*). The projection is a decision-prioritisation tool to be confirmed by a pilot, not a guaranteed return.

---

## 📊 What drives immunisation? (first-difference / DiD design)

| Intervention component | Δ effect (pp immun / pp coverage) | 95 % CI | p |
|---|---|---|---|
| Public institutional delivery | **+0.46** | +0.08 … +0.83 | 0.017 |
| Tetanus / ANC-immunisation contact | +0.65¹ | +0.26 … +1.03 | 0.001 |
| Vitamin A / VHND outreach | +0.13 | −0.11 … +0.38 | 0.28 |
| Postnatal home visits (HBNC) | +0.13 | −0.11 … +0.37 | 0.28 |
| MCP-card registration | −0.28 | −0.55 … −0.02 | 0.039 |
| IFA supplementation | ≈ 0.00 | — | 0.90 |

¹ Tetanus overlaps immunisation mechanically (same schedule/contact); it is **discounted 50 %** before costing in the reallocation model.

Effect sizes are OLS coefficients on the **NFHS-4 → NFHS-5 change**, with **HC1 robust standard errors**. For the distal nutrition outcome, **early first-trimester ANC** is the standout correlate of lower stunting.

![Effect sizes](figures/fig1_forest_immun.png)

---

## 🗂 Repository structure

```
├── reports/                    # Deliverables
│   ├── Evaluation_Report.pdf / .docx   # Full evaluation report (effect sizes, CIs, caveats)
│   ├── reallocation_model.xlsx         # Interactive, formula-driven reallocation model (reusable template)
│   └── Presentation_Summary.pptx       # 9-slide program-manager summary
├── src/                        # Reproducible analysis code
│   ├── parse_nfhs.py           # NFHS-5 district factsheets → tidy panel
│   ├── stats_engine.py         # numpy-only OLS + HC1 robust SEs + exact Student-t inference
│   ├── analysis.py             # regressions (region FE, state FE, first-difference)
│   ├── reallocation.py         # cost-effectiveness league table + reallocation scenario
│   ├── figures.py              # effect-size charts with uncertainty bands
│   └── build_*.py              # generate the Excel model / Word report / PPTX deck
├── data/
│   └── nfhs5_district_panel.csv   # 117 districts × key indicators (NFHS-5 & NFHS-4)
├── outputs/                    # Machine-readable results (JSON, CSV, regression tables)
├── figures/                    # Generated charts (fig1–fig5)
└── docs/                       # Challenge brief
```

---

## ▶️ Reproduce the analysis

```bash
pip install -r requirements.txt

cd src
python analysis.py        # regressions        → ../outputs/analysis_results.json
python reallocation.py     # league table + plan → ../outputs/reallocation_results.json
python figures.py          # charts              → ../figures/
python build_xlsx.py       # Excel model         → reallocation_model.xlsx
python build_report.py     # Word report
python build_deck.py       # PPTX deck
```

> `stats_engine.py` implements OLS, HC1 robust covariance, and the Student-t CDF/quantile (via the regularised incomplete beta) in **pure numpy** — so the statistics reproduce **without scipy or statsmodels**. Validated against known t-values and a nonparametric bootstrap.

---

## 🔬 Method (J-PAL / IPA playbook)

Three complementary specifications, read together, each with HC1 robust inference:

1. **Cross-sectional OLS + region fixed effects** — standardised effect sizes, directly comparable.
2. **State fixed effects** — within-state, across-district variation only.
3. **First-difference (NFHS-4 → NFHS-5)** — nets out every time-invariant district confounder; closest to causal.

Outcomes separate a **proximal** service metric (full immunisation, 12–23 mo) from a **distal** one (child stunting). Confounders held constant: female schooling, sanitation, clean cooking fuel, population age structure.

---

## ♻️ Reuse as a template (NGOs / State PMUs)

`reports/reallocation_model.xlsx` is fully formula-driven: every **blue** cell is an editable input (your own effect sizes, unit costs, baseline coverage, budget shares). The projected immunisation gain, its 95 % CI, and the ≥15 % success check **recompute automatically**. Drop in the full ~700-district NFHS file or your own programme MIS and re-run `src/` to regenerate everything.

---

## ⚠️ Limitations

- **Associations, not proven causal effects** — no randomisation; the first-difference design removes fixed but not time-varying confounders.
- **Purposive 117-district sample** with the north-east over-represented → limited external validity.
- **Unit costs** are national NHM norms, not district actuals.
- The reallocation **CI is wide**: the central estimate clears 15 %, but the lower bound is modest — confirm with a staged rollout.

---

## 📚 Data sources & references

- **NFHS-5 (2019–21) district factsheets** — IIPS / MoHFW, Govt. of India (rchiips.org/nfhs), via [pratapvardhan/NFHS-5](https://github.com/pratapvardhan/NFHS-5) machine-readable CSVs (CC BY 4.0).
- **Unit costs** — Janani Suraksha Yojana (₹1,400 + ₹600), Home-Based Newborn Care (₹250/newborn): National Health Mission (nhm.gov.in); cost per fully immunised child ≈ ₹1,440 (Indian Journal of Medical Research, 2012).
- **Framework** — J-PAL South Asia evaluations; 3ie evidence gap maps; Pratham/TaRL reallocation evidence.

## 📄 License

Code: **MIT**. Data: **CC BY 4.0** (see [`LICENSE`](LICENSE)).
