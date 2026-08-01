"""
Step 2 — estimation. Reproduces Tables 1 to 6 of the paper.

All models are survey-weighted logistic regressions with heteroskedasticity-
robust (HC1) standard errors. Results are reported as odds ratios and as
average marginal effects (AMEs): the weighted average difference in predicted
probability between remittance receipt and non-receipt, holding each
respondent's other characteristics at their observed values.

All estimates are associations. The data are cross-sectional and remittance
receipt is not randomly assigned, so no causal interpretation is warranted.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm

from build_data import load_all
from config import CONTROLS, COV_TYPE, OUTCOMES, OUTPUT


# --------------------------------------------------------------- helpers
def weighted_mean(df: pd.DataFrame, col: str, mask=None) -> float:
    """Survey-weighted mean of col, optionally within a subgroup."""
    sub = df if mask is None else df[mask]
    sub = sub[[col, "w"]].dropna()
    if len(sub) == 0:
        return np.nan
    return float(np.average(sub[col], weights=sub["w"]))


def fit_logit(df, outcome, regressor, controls=CONTROLS, probit=False):
    """
    Fit a weighted logit (or probit) and return odds ratio, CI, AME, p, N.

    Weights are normalised to sum to the sample size so that freq_weights
    reproduces survey-weighted point estimates without inflating precision.
    """
    cols = list(dict.fromkeys([outcome, regressor, "w"] + controls))
    d = df[cols].dropna().copy()
    d["wn"] = d["w"] * len(d) / d["w"].sum()

    family = sm.families.Binomial(
        link=sm.families.links.Probit() if probit else sm.families.links.Logit()
    )
    X = sm.add_constant(d[[regressor] + controls])
    model = sm.GLM(d[outcome], X, family=family, freq_weights=d["wn"]).fit(
        cov_type=COV_TYPE
    )

    # Average marginal effect, in percentage points.
    X1, X0 = X.copy(), X.copy()
    X1[regressor], X0[regressor] = 1, 0
    ame = float(
        np.average(model.predict(X1) - model.predict(X0), weights=d["wn"]) * 100
    )

    beta, se = model.params[regressor], model.bse[regressor]
    return {
        "OR": float(np.exp(beta)),
        "lo": float(np.exp(beta - 1.96 * se)),
        "hi": float(np.exp(beta + 1.96 * se)),
        "AME": ame,
        "p": float(model.pvalues[regressor]),
        "N": len(d),
    }


def fit_interaction(df, outcome, regressor, split, controls=CONTROLS):
    """Fit a model with regressor x split interaction; return the interaction term."""
    cols = list(dict.fromkeys([outcome, regressor, split, "w"] + controls))
    d = df[cols].dropna().copy()
    d["ix"] = d[regressor] * d[split]
    d["wn"] = d["w"] * len(d) / d["w"].sum()

    rhs = list(dict.fromkeys([regressor, split, "ix"] + [c for c in controls if c != split]))
    X = sm.add_constant(d[rhs])
    model = sm.GLM(d[outcome], X, family=sm.families.Binomial(), freq_weights=d["wn"]).fit(
        cov_type=COV_TYPE
    )
    return {
        "OR": float(np.exp(model.params["ix"])),
        "p": float(model.pvalues["ix"]),
        "N": len(d),
        "model": model,
    }


def fmt_p(p: float) -> str:
    """Three-decimal p-value convention used throughout the paper."""
    return "<0.001" if p < 0.001 else f"{p:.3f}"


# ---------------------------------------------------------------- tables
def table1(w24: pd.DataFrame) -> pd.DataFrame:
    """
    Table 1. Weighted descriptive statistics, 2024 wave.

    All three columns are restricted to respondents with non-missing
    remittance status (n = 981), matching the regression sample. Without
    this restriction the full-sample column would average over 1,000
    respondents while the subgroup columns cover only 981, which can place
    the full-sample figure outside the range of its own subgroups.
    """
    d = w24[w24["remit"].notna()].copy()
    rec, non = d["remit"] == 1, d["remit"] == 0

    rows = [
        ("Account ownership (%)", "account", 100, 1),
        ("Digital payment use (%)", "digpay", 100, 1),
        ("Saved at a financial institution (%)", "sav_f", 100, 1),
        ("Borrowed from a financial institution (%)", "bor_f", 100, 1),
        ("Female (%)", "female", 100, 1),
        ("Urban residence (%)", "urban", 100, 1),
        ("Owns a mobile phone (%)", "mobile", 100, 1),
        ("In workforce (%)", "emp", 100, 1),
        ("Tertiary education (%)", "educ3", 100, 1),
        ("Age (mean, years)", "age", 1, 1),
        ("Income quintile (mean, 1-5)", "incq", 1, 2),
    ]

    out = []
    for label, col, scale, dp in rows:
        out.append({
            "Variable": label,
            "All adults": round(weighted_mean(d, col) * scale, dp),
            "Recipients": round(weighted_mean(d, col, rec) * scale, dp),
            "Non-recipients": round(weighted_mean(d, col, non) * scale, dp),
        })
    out.append({
        "Variable": "Observations (unweighted)",
        "All adults": len(d),
        "Recipients": int(rec.sum()),
        "Non-recipients": int(non.sum()),
    })
    return pd.DataFrame(out)


def table2(w24: pd.DataFrame) -> pd.DataFrame:
    """Table 2. Remittance receipt and financial inclusion, 2024 wave."""
    rows = []
    for outcome, label in OUTCOMES:
        r = fit_logit(w24, outcome, "remit")
        rows.append({
            "Outcome": label,
            "Odds ratio": round(r["OR"], 2),
            "95% CI": f"[{r['lo']:.2f}, {r['hi']:.2f}]",
            "AME (pp)": f"{r['AME']:+.1f}",
            "p-value": fmt_p(r["p"]),
            "N": r["N"],
        })
    # International remittances, 2024 only.
    for outcome, label in [("account", "Account ownership †"), ("digpay", "Digital payment use †")]:
        r = fit_logit(w24, outcome, "remit_int")
        rows.append({
            "Outcome": label,
            "Odds ratio": round(r["OR"], 2),
            "95% CI": f"[{r['lo']:.2f}, {r['hi']:.2f}]",
            "AME (pp)": f"{r['AME']:+.1f}",
            "p-value": fmt_p(r["p"]),
            "N": r["N"],
        })
    return pd.DataFrame(rows)


def table3(pooled: pd.DataFrame) -> pd.DataFrame:
    """Table 3. Pooled models with remittance x year interaction."""
    rows = []
    for outcome, label in OUTCOMES:
        cols = list(dict.fromkeys([outcome, "remit", "year", "w"] + CONTROLS))
        d = pooled[cols].dropna().copy()
        d["rxy"] = d["remit"] * d["year"]
        d["wn"] = d["w"] * len(d) / d["w"].sum()

        X = sm.add_constant(d[["remit", "year", "rxy"] + CONTROLS])
        m = sm.GLM(d[outcome], X, family=sm.families.Binomial(), freq_weights=d["wn"]).fit(
            cov_type=COV_TYPE
        )
        rows.append({
            "Outcome": label,
            "Remittance OR (2021)": round(float(np.exp(m.params["remit"])), 2),
            "p": fmt_p(float(m.pvalues["remit"])),
            "Year 2024 OR": round(float(np.exp(m.params["year"])), 2),
            "p ": fmt_p(float(m.pvalues["year"])),
            "Interaction OR": round(float(np.exp(m.params["rxy"])), 2),
            "p  ": fmt_p(float(m.pvalues["rxy"])),
            "N": len(d),
        })
    return pd.DataFrame(rows)


def table4(w24: pd.DataFrame) -> pd.DataFrame:
    """Table 4. Heterogeneity: subgroup estimates."""
    subgroups = [
        ("Women",        w24["female"] == 1, ["female"]),
        ("Men",          w24["female"] == 0, ["female"]),
        ("Rural",        w24["urban"] == 0,  ["urban"]),
        ("Urban",        w24["urban"] == 1,  ["urban"]),
        ("Income Q1-Q2", w24["lowinc"] == 1, ["incq"]),
        ("Income Q3-Q5", w24["lowinc"] == 0, ["incq"]),
    ]
    rows = []
    for outcome, label in [("account", "Account ownership"), ("digpay", "Digital payment use")]:
        for name, mask, drop in subgroups:
            controls = [c for c in CONTROLS if c not in drop]
            r = fit_logit(w24[mask], outcome, "remit", controls)
            rows.append({
                "Outcome": label,
                "Subgroup": name,
                "AME (pp)": f"{r['AME']:+.1f}",
                "p-value": fmt_p(r["p"]),
                "N": r["N"],
            })
    return pd.DataFrame(rows)


def table5(w24: pd.DataFrame) -> pd.DataFrame:
    """
    Table 5. Formal tests of subgroup differences.

    Subgroup point estimates differing in magnitude is not evidence that the
    subgroups differ. These interaction tests are the formal test, and none
    reaches conventional significance: the subgroup patterns in Table 4 are
    suggestive, not established.
    """
    splits = [
        ("female", "Remittance x female"),
        ("urban",  "Remittance x urban"),
        ("lowinc", "Remittance x low income (Q1-Q2)"),
    ]
    rows = []
    for outcome, label in [("account", "Account ownership"), ("digpay", "Digital payment use")]:
        for split, name in splits:
            r = fit_interaction(w24, outcome, "remit", split)
            rows.append({
                "Outcome": label,
                "Interaction term": name,
                "Interaction OR": round(r["OR"], 2),
                "p-value": fmt_p(r["p"]),
                "N": r["N"],
            })
    return pd.DataFrame(rows)


def table6(w24: pd.DataFrame, w24_dk: pd.DataFrame) -> pd.DataFrame:
    """Table 6. Robustness: probit, alternative missing-data convention, wallet-inclusive saving."""
    rows = []
    for outcome, label in OUTCOMES:
        logit = fit_logit(w24, outcome, "remit")
        probit = fit_logit(w24, outcome, "remit", probit=True)
        rows.append({
            "Outcome": label,
            "Baseline logit AME (p)": f"{logit['AME']:+.1f} ({fmt_p(logit['p'])})",
            "Probit AME (p)": f"{probit['AME']:+.1f} ({fmt_p(probit['p'])})",
        })
    df = pd.DataFrame(rows)

    # Supplementary robustness reported in the table note and Section 6.5.
    alt = fit_logit(w24, "sav_alt", "remit")
    dk_bor = fit_logit(w24_dk, "bor_f", "remit")
    dk_sav = fit_logit(w24_dk, "sav_f", "remit")

    notes = pd.DataFrame([
        {"Check": "Formal saving, wallet-inclusive definition",
         "Result": f"AME {alt['AME']:+.1f} pp, OR {alt['OR']:.2f} "
                   f"[{alt['lo']:.2f}, {alt['hi']:.2f}], p = {fmt_p(alt['p'])}, N = {alt['N']}"},
        {"Check": "Formal borrowing, DK/refused coded negative",
         "Result": f"AME {dk_bor['AME']:+.1f} pp, p = {fmt_p(dk_bor['p'])}, N = {dk_bor['N']}"},
        {"Check": "Formal saving, DK/refused coded negative",
         "Result": f"AME {dk_sav['AME']:+.1f} pp, p = {fmt_p(dk_sav['p'])}, N = {dk_sav['N']}"},
    ])
    return df, notes


def context_statistics(w24, w21):
    """Descriptive figures quoted in Sections 1, 4 and 6.1 of the paper."""
    return pd.DataFrame([
        {"Statistic": "Account ownership 2021 (%)", "Value": round(weighted_mean(w21, "account") * 100, 1)},
        {"Statistic": "Account ownership 2024 (%)", "Value": round(weighted_mean(w24, "account") * 100, 1)},
        {"Statistic": "Digital payment use 2021 (%)", "Value": round(weighted_mean(w21, "digpay") * 100, 1)},
        {"Statistic": "Digital payment use 2024 (%)", "Value": round(weighted_mean(w24, "digpay") * 100, 1)},
        {"Statistic": "Domestic remittance receipt 2021 (%)", "Value": round(weighted_mean(w21, "remit") * 100, 1)},
        {"Statistic": "Domestic remittance receipt 2024 (%)", "Value": round(weighted_mean(w24, "remit") * 100, 1)},
        {"Statistic": "International remittance receipt 2024 (%)", "Value": round(weighted_mean(w24, "remit_int") * 100, 1)},
        {"Statistic": "Rural share 2021 (%)", "Value": round((1 - weighted_mean(w21, "urban")) * 100, 1)},
        {"Statistic": "Rural share 2024 (%)", "Value": round((1 - weighted_mean(w24, "urban")) * 100, 1)},
    ])


def main():
    w24, w21, pooled = load_all()
    w24_dk, _, _ = load_all(dk_negative=True)

    t1 = table1(w24)
    t2 = table2(w24)
    t3 = table3(pooled)
    t4 = table4(w24)
    t5 = table5(w24)
    t6, t6_notes = table6(w24, w24_dk)
    ctx = context_statistics(w24, w21)

    tables = {
        "table1_descriptives": t1,
        "table2_main": t2,
        "table3_pooled": t3,
        "table4_heterogeneity": t4,
        "table5_interactions": t5,
        "table6_robustness": t6,
        "table6_supplementary": t6_notes,
        "context_statistics": ctx,
    }

    for name, df in tables.items():
        df.to_csv(OUTPUT / f"{name}.csv", index=False)
        print(f"\n{'=' * 70}\n{name}\n{'=' * 70}")
        print(df.to_string(index=False))

    print(f"\n\nAll tables written to {OUTPUT}")
    return tables


if __name__ == "__main__":
    main()
