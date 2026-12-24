"""
Step 1: build the analysis dataset.

Input : data/NFHS-5-Districts.csv  (long format: one row per district x indicator)
Output: data/processed/analysis_dataset.csv  (wide format: one row per district)

The raw file is the district fact-sheet data from the National Family Health
Survey 2019-21 (NFHS-5), digitised by Pratap Vardhan and Bhanu K (CC BY 4.0).
Their README warns that quality checks were minimal, so step 1 also runs
sanity checks and prints anything odd.
"""

import pandas as pd
from pathlib import Path

RAW = "data/NFHS-5-Districts.csv"
OUT = "data/processed/analysis_dataset.csv"

# Indicator number in the fact sheet -> short name used in the analysis.
INDICATORS = {
    19: "menstrual_hygiene",     # women 15-24 using hygienic menstrual protection (%)
    15: "women_10yr_school",     # women with 10+ years of schooling (%)
    9:  "improved_sanitation",   # population in households with improved sanitation (%)
    10: "clean_fuel",            # households using clean cooking fuel (%), wealth proxy
    7:  "electricity",           # population in households with electricity (%)
    16: "child_marriage",        # women 20-24 married before 18 (%)
    14: "women_literate",        # women who are literate (%)
}


def load_wide(path=RAW):
    """Return one row per district with the chosen indicators as columns."""
    raw = pd.read_csv(path)
    # Indicator names start with their number, e.g. "19. Women age 15-24 ..."
    raw["number"] = raw["Indicator"].str.extract(r"^(\d+)\.")[0].astype(int)
    # Non-numeric entries (suppressed cells) become NaN rather than crashing.
    raw["value"] = pd.to_numeric(raw["NFHS-5"], errors="coerce")

    columns = {}
    for number, name in INDICATORS.items():
        part = raw[raw["number"] == number]
        columns[name] = part.set_index(["State", "District"])["value"]
    wide = pd.DataFrame(columns).reset_index()
    return wide


def check(wide):
    """Print basic checks: size, missing values, impossible values, duplicates."""
    print(f"Districts: {len(wide)}  States/UTs: {wide['State'].nunique()}")
    print("Missing values per column:")
    print(wide.isna().sum().to_string())
    values = wide.drop(columns=["State", "District"])
    assert ((values >= 0) & (values <= 100)).all().all(), "A percentage is outside 0-100"
    dupes = wide.duplicated(["State", "District"]).sum()
    assert dupes == 0, "Duplicate state-district rows"
    print("Checks passed: all percentages in 0-100, no duplicate districts.")


if __name__ == "__main__":
    wide = load_wide()
    check(wide)
        Path(OUT).parent.mkdir(parents=True, exist_ok=True)
    wide.to_csv(OUT, index=False)
    print(f"Saved {OUT}")
