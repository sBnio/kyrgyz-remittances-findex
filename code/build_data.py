"""
Step 1 — construct the analysis dataset from the raw Global Findex microdata.

Loads the 2021 and 2024 Kyrgyz Republic waves, harmonises variable names
across waves, and derives the outcome, regressor and control variables used
throughout the paper.

Variable definitions follow the pre-analysis note dated 18 July 2026
(docs/pre-analysis-note.md), recorded before any estimation.
"""

import numpy as np
import pandas as pd

from config import FILE_2021, FILE_2024, check_data_present


def yes_no(series: pd.Series) -> pd.Series:
    """
    Recode a Findex yes/no item to 1/0.

    Findex codes 1 = yes, 2 = no, 3 = don't know, 4 = refused. Values 3 and 4
    are mapped to missing and excluded from the analysis of that variable.
    The alternative convention (coding them as negative responses) is applied
    separately in the robustness checks.
    """
    return series.map({1: 1.0, 2: 0.0})


def yes_no_dk_negative(series: pd.Series) -> pd.Series:
    """Robustness variant: treat don't know and refused as negative responses."""
    return series.map({1: 1.0, 2: 0.0, 3: 0.0, 4: 0.0}).fillna(0.0)


def _common_controls(frame: pd.DataFrame, raw: pd.DataFrame) -> None:
    """
    Attach the demographic controls shared by both waves.

    Note on the float cast. Stata files store age as int8, and squaring an
    int8 overflows and wraps around silently: age 42 becomes -28 rather than
    1764. Casting to float before squaring makes the result identical whether
    the input arrived as .dta or .csv. Income quintile is cast for the same
    reason.
    """
    frame["female"] = (raw["female"] == 1).astype(float)
    frame["age"] = raw["age"].astype(float)
    frame["age2"] = raw["age"].astype(float) ** 2
    frame["educ2"] = (raw["educ"] == 2).astype(float)
    frame["educ3"] = (raw["educ"] == 3).astype(float)
    frame["incq"] = raw["inc_q"].astype(float)
    frame["emp"] = (raw["emp_in"] == 1).astype(float)


def build_wave(raw: pd.DataFrame, year_flag: int, dk_negative: bool = False) -> pd.DataFrame:
    """
    Build the analysis frame for one wave.

    year_flag: 1 for the 2024 wave, 0 for the 2021 wave. Used as the year
    indicator in the pooled models.

    Note on harmonisation. The two waves use different variable names for
    three concepts:

        concept              2021 wave          2024 wave
        -------------------------------------------------------
        domestic remittance  fin28              fh2
        urbanicity           urbanicity_f2f     urbanicity
        mobile phone         mobileowner        con1

    Both codebooks code urbanicity identically (1 = rural, 2 = urban) and
    cite the same OECD-EU classification approach. The differing variable
    names are documented here because they are one possible clue to the
    cross-wave difference in measured rural share discussed in Section 4
    of the paper.
    """
    recode = yes_no_dk_negative if dk_negative else yes_no

    df = pd.DataFrame()
    df["w"] = raw["wgt"]
    df["year"] = year_flag

    # Outcomes. account and anydigpayment are constructed indicators supplied
    # by the World Bank and are already 0/1.
    df["account"] = raw["account"]
    df["digpay"] = raw["anydigpayment"]
    df["sav_f"] = recode(raw["fin17a"])   # saved at a financial institution
    df["bor_f"] = recode(raw["fin22a"])   # borrowed from a financial institution

    if year_flag == 1:  # 2024 wave
        df["remit"] = recode(raw["fh2"])        # domestic remittance receipt
        df["remit_int"] = recode(raw["fh2a"])   # international, 2024 only
        df["urban"] = (raw["urbanicity"] == 2).astype(float)
        df["mobile"] = recode(raw["con1"])

        # Robustness: formal saving including mobile-money accounts.
        # Missing only when both component items are missing.
        wallet_inclusive = (
            (recode(raw["fin17a"]) == 1) | (recode(raw["fin17b"]) == 1)
        ).astype(float)
        wallet_inclusive[raw["fin17a"].isna() & raw["fin17b"].isna()] = np.nan
        df["sav_alt"] = wallet_inclusive
    else:  # 2021 wave
        df["remit"] = recode(raw["fin28"])
        df["remit_int"] = np.nan                # not available in 2021
        df["urban"] = (raw["urbanicity_f2f"] == 2).astype(float)
        df["mobile"] = recode(raw["mobileowner"])
        df["sav_alt"] = np.nan

    _common_controls(df, raw)

    # Heterogeneity split used in Tables 4 and 5.
    df["lowinc"] = (df["incq"] <= 2).astype(float)

    return df


def _read_any(path):
    """
    Read a microdata file in whichever format it was distributed.

    The World Bank ships these files as Stata (.dta) or CSV depending on the
    wave and the download option chosen, so the format is detected from the
    extension rather than assumed.
    """
    suffix = path.suffix.lower()
    if suffix == ".dta":
        return pd.read_stata(path, convert_categoricals=False)
    if suffix in (".csv", ".txt"):
        return pd.read_csv(path)
    if suffix in (".xlsx", ".xls"):
        return pd.read_excel(path)
    raise SystemExit(
        f"\nUnrecognised data format: {path.name}\n"
        "Expected .dta, .csv or .xlsx. Convert the file or edit _read_any() "
        "in code/build_data.py.\n"
    )


def load_all(dk_negative: bool = False):
    """
    Load both waves and return (wave_2024, wave_2021, pooled).

    Set dk_negative=True to reproduce the robustness specification in which
    don't know and refused responses are coded as negative rather than
    excluded.
    """
    check_data_present()

    raw24 = _read_any(FILE_2024)
    raw21 = _read_any(FILE_2021)
    raw24.columns = [c.lower() for c in raw24.columns]
    raw21.columns = [c.lower() for c in raw21.columns]

    wave24 = build_wave(raw24, year_flag=1, dk_negative=dk_negative)
    wave21 = build_wave(raw21, year_flag=0, dk_negative=dk_negative)
    pooled = pd.concat([wave24, wave21], ignore_index=True)

    return wave24, wave21, pooled


if __name__ == "__main__":
    w24, w21, pool = load_all()
    print(f"2024 wave: {len(w24)} observations")
    print(f"2021 wave: {len(w21)} observations")
    print(f"pooled:    {len(pool)} observations")
    print(f"\n2024 non-missing remittance status: {w24['remit'].notna().sum()}")
    print("(this is the n = 981 analysis sample used in Table 1 and Table 2)")
