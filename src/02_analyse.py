"""
Step 2: analysis.

Question: across Indian districts, how is the share of young women using
hygienic menstrual protection related to (a) household sanitation and
(b) women's schooling, once we account for wealth and for the state a
district sits in?

Everything here is association between district-level percentages. It cannot
show that sanitation or schooling *causes* better menstrual hygiene.
"""

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.diagnostic import het_breuschpagan

DATA = "data/processed/analysis_dataset.csv"
rng = np.random.default_rng(2027)

df = pd.read_csv(DATA)
n = len(df)

# ------------------------------------------------------------------ 1. describe
desc = df.drop(columns=["State", "District"]).describe().T[["mean", "std", "min", "50%", "max"]].round(1)
desc.to_csv("outputs/table1_descriptives.csv")
corr = df[["menstrual_hygiene", "improved_sanitation", "women_10yr_school", "clean_fuel", "child_marriage"]].corr().round(2)
corr.to_csv("outputs/table2_correlations.csv")

# ------------------------------------------------------------------ 2. models
formulas = {
    "M1 sanitation only":              "menstrual_hygiene ~ improved_sanitation",
    "M2 schooling only":               "menstrual_hygiene ~ women_10yr_school",
    "M3 both":                         "menstrual_hygiene ~ improved_sanitation + women_10yr_school",
    "M4 both + clean fuel (wealth)":   "menstrual_hygiene ~ improved_sanitation + women_10yr_school + clean_fuel",
    "M5 M4 + state fixed effects":     "menstrual_hygiene ~ improved_sanitation + women_10yr_school + clean_fuel + C(State)",
}
state_codes = pd.factorize(df["State"])[0]
fits, rows = {}, []
for name, f in formulas.items():
    # Standard errors clustered by state, because districts in one state share
    # policies and survey design and are not independent of each other.
    m = smf.ols(f, data=df).fit(cov_type="cluster", cov_kwds={"groups": state_codes})
    fits[name] = m
    for term in ["improved_sanitation", "women_10yr_school", "clean_fuel"]:
        if term in m.params:
            lo, hi = m.conf_int().loc[term]
            rows.append({"model": name, "term": term, "coef": m.params[term], "se": m.bse[term],
                         "p": m.pvalues[term], "ci_low": lo, "ci_high": hi, "n": int(m.nobs), "r2": m.rsquared})
table3 = pd.DataFrame(rows).round(3)
table3.to_csv("outputs/table3_models.csv", index=False)

# ------------------------------------------------------------------ 3. robustness
robust = []
m5 = fits["M5 M4 + state fixed effects"]

# (a) HC3 heteroskedasticity-robust errors instead of clustering
hc3 = smf.ols(formulas["M5 M4 + state fixed effects"], data=df).fit(cov_type="HC3")
for t in ["improved_sanitation", "women_10yr_school"]:
    robust.append({"check": "HC3 errors (M5)", "term": t, "coef": hc3.params[t], "p": hc3.pvalues[t]})

# (b) drop influential districts (Cook's distance > 4/n) and refit M5
ols5 = smf.ols(formulas["M5 M4 + state fixed effects"], data=df).fit()
cooks = ols5.get_influence().cooks_distance[0]
keep = cooks <= 4 / n
trimmed = df[keep]
m5t = smf.ols(formulas["M5 M4 + state fixed effects"], data=trimmed).fit(
    cov_type="cluster", cov_kwds={"groups": pd.factorize(trimmed["State"])[0]})
for t in ["improved_sanitation", "women_10yr_school"]:
    robust.append({"check": f"Drop {int((~keep).sum())} influential districts (M5)", "term": t,
                   "coef": m5t.params[t], "p": m5t.pvalues[t]})

# (c) Maharashtra only (36 districts, your home state): no state dummies needed
mh = df[df["State"] == "Maharashtra"]
mmh = smf.ols(formulas["M4 both + clean fuel (wealth)"], data=mh).fit(cov_type="HC3")
for t in ["improved_sanitation", "women_10yr_school"]:
    robust.append({"check": "Maharashtra only (M4, HC3)", "term": t, "coef": mmh.params[t], "p": mmh.pvalues[t]})

# (d) pairs bootstrap over STATES for the fixed-effects model. With only 21
#     states, cluster-robust errors can be too optimistic, so we resample whole
#     states and look at the spread of the coefficient directly.
vars_ = ["improved_sanitation", "women_10yr_school", "clean_fuel"]
within = df.copy()
for c in ["menstrual_hygiene"] + vars_:
    within[c] = within[c] - within.groupby("State")[c].transform("mean")   # remove state means
groups = {s: g for s, g in within.groupby("State")}
states = list(groups)
draws = []
for _ in range(2000):
    chosen = rng.choice(states, size=len(states), replace=True)
    stack = pd.concat([groups[s] for s in chosen])
    X = stack[vars_].to_numpy()
    y = stack["menstrual_hygiene"].to_numpy()
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    draws.append(beta)
draws = np.array(draws)
boot = pd.DataFrame({
    "term": vars_,
    "boot_ci_low": np.percentile(draws, 2.5, axis=0),
    "boot_ci_high": np.percentile(draws, 97.5, axis=0),
}).round(3)
boot.to_csv("outputs/table5_state_bootstrap.csv", index=False)

table4 = pd.DataFrame(robust).round(3)
table4.to_csv("outputs/table4_robustness.csv", index=False)

# ------------------------------------------------------------------ 4. diagnostics
X = df[["improved_sanitation", "women_10yr_school", "clean_fuel"]].assign(const=1.0)
vif = pd.DataFrame({"variable": X.columns[:-1],
                    "VIF": [variance_inflation_factor(X.values, i) for i in range(3)]}).round(2)
vif.to_csv("outputs/table6_vif.csv", index=False)
bp_stat, bp_p, _, _ = het_breuschpagan(ols5.resid, ols5.model.exog)

# standardised coefficients from M4 (effect of a 1 s.d. difference, in s.d. of the outcome)
z = df[["menstrual_hygiene", "improved_sanitation", "women_10yr_school", "clean_fuel"]]
z = (z - z.mean()) / z.std()
zm = smf.ols("menstrual_hygiene ~ improved_sanitation + women_10yr_school + clean_fuel", data=z).fit()
std_coefs = zm.params.round(3)

# ------------------------------------------------------------------ 5. figures
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, x, label in [(axes[0], "improved_sanitation", "Population with improved household sanitation (%)"),
                     (axes[1], "women_10yr_school", "Women with 10+ years of schooling (%)")]:
    ax.scatter(df[x], df["menstrual_hygiene"], s=12, alpha=0.5, color="#555555")
    b = np.polyfit(df[x], df["menstrual_hygiene"], 1)
    xs = np.linspace(df[x].min(), df[x].max(), 50)
    ax.plot(xs, b[0] * xs + b[1], color="black")
    beed = df[(df["State"] == "Maharashtra") & (df["District"] == "Bid")]
    ax.scatter(beed[x], beed["menstrual_hygiene"], s=60, facecolors="none", edgecolors="black", linewidths=1.5)
    ax.annotate("Beed", (beed[x].iloc[0], beed["menstrual_hygiene"].iloc[0]), xytext=(6, -12), textcoords="offset points")
    ax.set_xlabel(label)
    ax.set_ylim(25, 105)
axes[0].set_ylabel("Women 15-24 using hygienic menstrual\nprotection (%)")
fig.suptitle("NFHS-5 districts (n = %d)" % n)
fig.tight_layout()
fig.savefig("outputs/fig1_scatter.png", dpi=160)
plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 3.6))
sub = table3[table3["term"].isin(["improved_sanitation", "women_10yr_school"])]
labels = [f"{r.model.split(' ')[0]} {r.term.replace('_', ' ')}" for r in sub.itertuples()]
ax.errorbar(sub["coef"], range(len(sub)), xerr=[sub["coef"] - sub["ci_low"], sub["ci_high"] - sub["coef"]],
            fmt="o", color="black", capsize=3)
ax.axvline(0, color="grey", linewidth=0.8)
ax.set_yticks(range(len(sub))); ax.set_yticklabels(labels, fontsize=8)
ax.set_xlabel("Change in outcome (percentage points) per 1-point difference, 95% CI")
fig.tight_layout()
fig.savefig("outputs/fig2_coefficients.png", dpi=160)
plt.close(fig)

# ------------------------------------------------------------------ 6. write a results summary
def row(model, term):
    r = table3[(table3.model == model) & (table3.term == term)].iloc[0]
    return r
lines = []
lines.append(f"Districts analysed: {n} across {df['State'].nunique()} states/UTs (NFHS-5 fact sheets).")
for model in formulas:
    s = row(model, "improved_sanitation") if "schooling only" not in model else None
    c = row(model, "women_10yr_school") if "sanitation only" not in model else None
    txt = f"{model}: R2 = {fits[model].rsquared:.2f}"
    if s is not None: txt += f"; sanitation coef {s.coef:.2f} (95% CI {s.ci_low:.2f} to {s.ci_high:.2f})"
    if c is not None: txt += f"; schooling coef {c.coef:.2f} (95% CI {c.ci_low:.2f} to {c.ci_high:.2f})"
    lines.append(txt)
lines.append("Standardised M4 coefficients: " + ", ".join(f"{k} {v}" for k, v in std_coefs.items() if k != "Intercept"))
lines.append("State-bootstrap 95% CIs (M5, within-state): " + "; ".join(
    f"{r.term} {r.boot_ci_low:.2f} to {r.boot_ci_high:.2f}" for r in boot.itertuples()))
lines.append(f"Breusch-Pagan test for heteroskedasticity (M5): p = {bp_p:.3f}")
lines.append("VIF: " + ", ".join(f"{r.variable} {r.VIF}" for r in vif.itertuples()))
lines.append("Robustness: " + "; ".join(f"{r.check} {r.term} {r.coef:.2f} (p={r.p:.3f})" for r in table4.itertuples()))
beed = df[(df["State"] == "Maharashtra") & (df["District"] == "Bid")].iloc[0]
pred = ols5.predict(df[(df["State"] == "Maharashtra") & (df["District"] == "Bid")]).iloc[0]
lines.append(f"Beed (listed as 'Bid'): observed menstrual hygiene {beed.menstrual_hygiene:.1f}%, model M5 predicts {pred:.1f}%.")
open("outputs/results_summary.txt", "w").write("\n".join(lines))
print("\n".join(lines))
