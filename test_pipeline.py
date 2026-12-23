"""Checks on the cleaned data. Run after step 1: python src/test_pipeline.py"""
import pandas as pd

df = pd.read_csv("data/processed/analysis_dataset.csv")

assert len(df) == 341, "expected 341 districts"
assert df["State"].nunique() == 21, "expected 21 states/UTs"
key = ["menstrual_hygiene", "improved_sanitation", "women_10yr_school", "clean_fuel"]
assert df[key].notna().all().all(), "missing values in a key variable"
assert ((df[key] >= 0) & (df[key] <= 100)).all().all(), "a percentage is outside 0-100"
assert not df.duplicated(["State", "District"]).any(), "duplicate district rows"
# Spot check against the raw file: Beed is spelled 'Bid' in NFHS-5 and sits in Maharashtra.
beed = df[(df["State"] == "Maharashtra") & (df["District"] == "Bid")]
assert len(beed) == 1, "Beed (Bid) not found exactly once"
print("All checks passed.")
