# Menstrual Hygiene, Sanitation and Women's Schooling Across Indian Districts

A district-level econometric analysis of National Family Health Survey (NFHS-5, 2019–21) data using Python.

## Research Question

Across Indian districts, how is the proportion of young women using hygienic menstrual protection associated with household sanitation and women's schooling, after accounting for household economic conditions and state-level differences?

The question emerges from fieldwork. In a school in Karnataka, girls began attending once washrooms were built, while in Beed, menstruation presents an economic liability for women engaged in sugarcane cutting. This project uses multi-state district-level data to examine how infrastructure and educational attainment are associated with menstrual hygiene outcomes, without claiming causality.

## Data

- **Source:** National Family Health Survey (NFHS-5), 2019–21 district fact sheets, digitised by Pratap Vardhan and Bhanu K.
- **Coverage:** 341 districts across 21 Indian states and union territories.
- **Unit of analysis:** District.
- **Dataset:** `data/NFHS-5-Districts.csv`
- **Data licence:** CC BY 4.0 (`data/LICENSE-CC-BY-4.0.txt`)
- **Original repository:** https://github.com/pratapvardhan/NFHS-5

The source authors acknowledge limited data quality checks. The cleaning pipeline therefore incorporates range, completeness and duplicate checks. Individual estimates should be cross-verified against official NFHS fact sheets where necessary.

## Variables

All variables are measured as district-level percentages.

| Variable | Definition |
|---|---|
| `menstrual_hygiene` | Women aged 15–24 using hygienic methods of menstrual protection |
| `improved_sanitation` | Population living in households with improved sanitation |
| `women_10yr_school` | Women with ten or more years of schooling |
| `clean_fuel` | Households using clean cooking fuel, employed as a proxy for household economic conditions |

## Methodology

The analysis employs five progressively specified ordinary least squares (OLS) regression models.

| Model | Specification |
|---|---|
| M1 | Sanitation |
| M2 | Women's schooling |
| M3 | Sanitation and schooling |
| M4 | Sanitation, schooling and clean cooking fuel |
| M5 | M4 with state fixed effects |

Additional statistical procedures include:

- Descriptive statistics and correlation analysis.
- State-clustered standard errors.
- HC3 heteroskedasticity-robust standard errors.
- Sensitivity analysis using Cook's distance.
- Maharashtra-specific subgroup analysis.
- State-level bootstrap inference with 2,000 replications.
- Variance inflation factors (VIF).
- Breusch–Pagan test for heteroskedasticity.
- Standardised regression coefficients.

## Key Findings

In the fully specified model, controlling for clean cooking fuel and state fixed effects:

| Indicator | Coefficient | 95% confidence interval |
|---|---:|---:|
| Improved sanitation | 0.28 | 0.22–0.33 |
| Women's schooling | 0.40 | 0.25–0.54 |

A 10-percentage-point difference in improved sanitation coverage is associated with approximately 2.8 percentage points higher menstrual hygiene use. A corresponding difference in women's schooling is associated with approximately 4.0 percentage points higher use.

The fully specified model has an R² of 0.83, partly reflecting differences across states.

The primary associations remain broadly stable under alternative standard errors, the exclusion of influential observations and state-level bootstrap inference. Maharashtra-specific estimates, however, are comparatively imprecise.

Beed records an observed menstrual hygiene rate of 70.7%, approximately four percentage points below its model-fitted value of 74.7%.

Detailed results are available in `outputs/results_summary.txt`.

## Visualisations

### Bivariate Relationships

![Scatter plots](outputs/fig1_scatter.png)

### Regression Coefficients and Confidence Intervals

![Coefficient estimates](outputs/fig2_coefficients.png)

## Reproducing the Analysis

Run the following commands from the repository's root directory:

```bash
pip install -r requirements.txt
python src/01_clean.py
python src/test_pipeline.py
python src/02_analyse.py
```

The pipeline generates the processed dataset, statistical tables, diagnostic results and visualisations.

## Repository Structure

```text
data/
    NFHS-5-Districts.csv
    LICENSE-CC-BY-4.0.txt
src/
    01_clean.py
    02_analyse.py
    test_pipeline.py
outputs/
    fig1_scatter.png
    fig2_coefficients.png
    results_summary.txt
    table1_descriptives.csv
    table2_correlations.csv
    table3_models.csv
    table4_robustness.csv
    table5_state_bootstrap.csv
    table6_vif.csv
policy_brief.md
requirements.txt
README.md
LICENSE
```

## Limitations

- District-level associations cannot be directly extrapolated to individual women because of the ecological fallacy.
- Household sanitation coverage does not measure access to school washrooms.
- Unobserved factors, including income, local governance and access to markets, may confound the estimated relationships.
- Clean cooking fuel is an imperfect proxy for household economic conditions.
- District-level survey estimates are subject to sampling uncertainty.
- The limited number of state clusters warrants caution in statistical inference.
- The available dataset does not cover every Indian district.
- The cross-sectional research design does not establish causality.

## Future Research

- Incorporate individual-level NFHS-5 data to investigate household and individual-level relationships.
- Integrate NFHS-4 data to examine changes over time and explore stronger identification strategies.
- Incorporate UDISE+ school sanitation indicators to investigate the relationship between educational infrastructure and menstrual hygiene.

## Policy Implications

The findings suggest that menstrual hygiene, sanitation infrastructure and women's educational attainment are interconnected dimensions of development. Integrated policy interventions warrant further investigation, particularly through individual-level and longitudinal research.

A concise policy interpretation is available in `policy_brief.md`.
## Independent Research Reviews

The project has undergone independent academic and quantitative review, examining its research design, econometric methodology, statistical interpretation and policy relevance.

| Reviewer | Review focus | Review |
|---|---|---|
| **Dr. Anitha V.** — Assistant Professor, St. Joseph's University | Research design, academic methodology and public policy relevance | [Read academic review](reviews/academic_review.md) |
| **Sahil Walia** — Alumnus, Delhi School of Economics and Shri Ram College of Commerce | Applied econometrics, statistical methodology and computational reproducibility | [Read econometric review](reviews/econometric_review.md) |

Both reviews were completed on 25 December 2026 in an independent personal capacity and do not constitute institutional endorsements.

## Citation

Pratap Vardhan and Bhanu K (2020). *Dataset for NFHS-5: National Family Health Survey (2019–20).* Available at: https://github.com/pratapvardhan/NFHS-5 (Accessed: 23 December 2026).
