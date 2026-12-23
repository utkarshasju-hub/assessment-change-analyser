# Menstrual hygiene, sanitation and women's schooling across Indian districts

A district-level regression analysis of NFHS-5 (2019-21) data, written in Python.

## Question

Across Indian districts, how is the share of young women using hygienic menstrual
protection related to (a) household sanitation and (b) women's schooling, once
wealth and the state a district sits in are accounted for?

The question comes from fieldwork. In a school in Karnataka, girls began attending
once washrooms were built, and in Beed, menstruation is an economic liability for
women who cut sugarcane. This project asks, with national data, how far
infrastructure and schooling go together with menstrual hygiene. It cannot say
whether either one causes it.

## Data

- `data/NFHS-5-Districts.csv`: district fact sheets from the National Family Health
  Survey 2019-21, digitised by Pratap Vardhan and Bhanu K
  (https://github.com/pratapvardhan/NFHS-5), licensed CC BY 4.0
  (`data/LICENSE-CC-BY-4.0.txt`). It covers 341 districts in 21 states and union
  territories. Other states are not in this file.
- The source authors warn that quality checks were minimal. Step 1 runs range and
  duplicate checks, and any figure you quote should be rechecked against the
  official fact sheet at http://rchiips.org/nfhs/.
- District fact sheets here contain 104 indicators. They do not include women's
  bank-account use, phone ownership or household decision-making, which are only in
  the state fact sheets, so this project does not analyse those.

## Variables (all percentages, district level)

| Name | Meaning |
| --- | --- |
| `menstrual_hygiene` | Women 15-24 using hygienic methods of protection (outcome) |
| `improved_sanitation` | Population in households with improved sanitation |
| `women_10yr_school` | Women with 10 or more years of schooling |
| `clean_fuel` | Households using clean cooking fuel (wealth proxy) |

## Run

```
pip install -r requirements.txt
python src/01_clean.py        # builds data/processed/analysis_dataset.csv, runs checks
python src/test_pipeline.py   # sanity checks
python src/02_analyse.py      # models, robustness, figures -> outputs/
```

## Method

1. Descriptive statistics and correlations (`outputs/table1`, `table2`).
2. Five nested OLS models, adding sanitation, schooling, clean fuel and finally state
   fixed effects. Standard errors are clustered by state (`table3`).
3. Robustness checks (`table4`, `table5`): heteroskedasticity-robust errors, dropping
   influential districts (Cook's distance), a Maharashtra-only model, and a bootstrap
   that resamples whole states, since only 21 clusters can make clustered errors too
   optimistic.
4. Diagnostics: variance inflation factors and a Breusch-Pagan test (`table6`).

## Results

Full numbers are in `outputs/results_summary.txt`. In the fully specified model (state fixed
effects, controlling for clean fuel), a district with 10 percentage points more
households with improved sanitation has about 2.8 points higher menstrual hygiene use,
and 10 points more women with 10+ years of schooling goes with about 4.0 points higher.
Both coefficients keep their sign and size when errors are changed, 15 influential
districts are dropped, or states are bootstrapped. Within Maharashtra alone (36
districts) the estimates are too imprecise to say much. Beed's observed value (70.7%)
is about 4 points below what the model predicts for a district like it (74.7%).

## Limits

- These are district averages. A relationship across districts need not hold for
  individual women (ecological fallacy).
- Sanitation is measured for households, not school washrooms.
- Schooling, sanitation and menstrual hygiene may all reflect something unmeasured
  (income, local governance, access to markets). Clean fuel is only a rough proxy.
- Percentages come from sample surveys and carry sampling error; district estimates
  are less precise than state ones.
- Twenty-one states give few clusters, which is why a state-level bootstrap is
  reported alongside.

## Next steps

- Join in the unit-level NFHS-5 data (free with registration from the DHS Program) to
  test the relationship for individual women.
- Add NFHS-4 and look at changes over time, which is closer to a causal design.
- Add school washroom data (UDISE+) to test the school-level link directly.

## Citation

Pratap Vardhan and Bhanu K (2020) *Dataset for NFHS-5: National Family Health Survey
(2019-20)*. Available at: https://github.com/pratapvardhan/NFHS-5 (Accessed: 23 December
2026).
