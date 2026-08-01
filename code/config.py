"""
Shared configuration for the replication package.

Paths are resolved relative to the repository root, so the package runs from
any location without editing. Place the two microdata files in data/raw/ as
described in data/README.md before running.

File discovery is deliberately forgiving: the 2021 and 2024 waves are located
by pattern rather than by exact filename, and either Stata (.dta) or CSV
format is accepted for each wave. This is because the World Bank distributes
these files under several different names and formats.
"""

from pathlib import Path

# ---------------------------------------------------------------- paths
ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "output"
OUTPUT.mkdir(exist_ok=True)


def _find(patterns, label):
    """
    Locate a data file by trying a list of filename patterns.

    Returns the first match, preferring .dta over .csv when both exist
    (Stata files carry variable labels and value labels).
    Returns None if nothing matches, so check_data_present can report clearly.
    """
    if not DATA_RAW.exists():
        return None
    candidates = []
    for pattern in patterns:
        candidates.extend(DATA_RAW.glob(pattern))
    # Deduplicate while preserving order, then prefer .dta
    seen, unique = set(), []
    for c in candidates:
        if c.name not in seen:
            seen.add(c.name)
            unique.append(c)
    unique.sort(key=lambda p: 0 if p.suffix.lower() == ".dta" else 1)
    return unique[0] if unique else None


# 2021 wave: distributed as micro_kgz.dta / micro_kgz.csv, among other names.
FILE_2021 = _find(
    ["micro_kgz.*", "*2021*FINDEX*.*", "*KGZ_2021*.*", "*findex*2021*.*"],
    "2021 wave",
)

# 2024 wave (released as Global Findex 2025).
FILE_2024 = _find(
    [
        "Findex_Microdata_2025*.*",
        "*Microdata_2025*.*",
        "*2024*FINDEX*.*",
        "*KGZ_2024*.*",
        "*findex*2025*.*",
    ],
    "2024 wave",
)

# ------------------------------------------------------------ estimation
# Control set used in every model, as specified in the pre-analysis note
# (docs/pre-analysis-note.md) prior to estimation.
CONTROLS = [
    "female",     # respondent is female
    "age",        # age in years
    "age2",       # age squared
    "educ2",      # secondary education (base: primary or less)
    "educ3",      # tertiary education
    "incq",       # within-country income quintile, 1-5
    "emp",        # in workforce
    "urban",      # urban residence
    "mobile",     # owns a mobile phone
]

# Heteroskedasticity-robust covariance estimator.
COV_TYPE = "HC1"

# Outcome variables and display labels.
OUTCOMES = [
    ("account", "Account ownership"),
    ("digpay",  "Digital payment use"),
    ("sav_f",   "Formal saving"),
    ("bor_f",   "Formal borrowing"),
]


def check_data_present() -> None:
    """Fail early with a clear, actionable message if the microdata are missing."""
    missing = []
    if FILE_2021 is None:
        missing.append("2021 wave  (expected something like micro_kgz.dta)")
    if FILE_2024 is None:
        missing.append("2024 wave  (expected something like "
                       "Findex_Microdata_2025_updateKyrgyz_Republic.csv)")

    if not missing:
        return

    # Show what IS in the folder, which is almost always enough to diagnose.
    if DATA_RAW.exists():
        found = sorted(p.name for p in DATA_RAW.iterdir() if p.is_file())
        listing = ("\n  ".join(found) if found
                   else "(the folder exists but is empty)")
    else:
        listing = f"(the folder {DATA_RAW.relative_to(ROOT)} does not exist yet)"

    raise SystemExit(
        "\nCould not find these microdata files:\n  "
        + "\n  ".join(missing)
        + f"\n\nWhat is currently in data/raw/:\n  {listing}"
        + "\n\nThe Global Findex microdata are not redistributed in this "
          "repository. Download them from the World Bank Microdata Library "
          "and place them in data/raw/.\nSee data/README.md for instructions "
          "and the DOIs.\n\nEither .dta or .csv format works for either wave.\n"
    )


def describe_files() -> str:
    """Human-readable summary of which files were located, for run_all output."""
    def show(path):
        return path.name if path is not None else "NOT FOUND"
    return f"2021: {show(FILE_2021)}\n      2024: {show(FILE_2024)}"
