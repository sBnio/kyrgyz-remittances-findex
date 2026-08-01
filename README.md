[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21743262.svg)](https://doi.org/10.5281/zenodo.21743262)
# Remittances and Digital Financial Inclusion in Kyrgyzstan

Replication package for the working paper *Remittances and Digital Financial
Inclusion in Kyrgyzstan: Micro-Level Evidence from the Global Findex 2025*
(Shakirov, 2026).

Reproduces all six tables and both figures from the raw World Bank microdata
in a single command.

---

## What the paper does

Kyrgyzstan combines extreme remittance dependence with one of the fastest
recent expansions of financial inclusion recorded in the Global Findex
database. This paper asks whether the two are connected, using individual-level
data from the 2021 and 2024 waves (n = 1,000 each).

Headline results, from survey-weighted logistic regressions with a full
control set:

| Outcome | Association with domestic remittance receipt |
|---|---|
| Account ownership | +9.9 percentage points (OR 1.81, p < 0.001) |
| Digital payment use | +14.4 percentage points (OR 2.24, p < 0.001) |
| Formal borrowing | +7.9 percentage points (OR 1.91, p < 0.001) |
| Formal saving (bank only) | +3.9 percentage points (p = 0.123) |
| Formal saving (incl. mobile wallet) | +7.6 percentage points (p = 0.003) |

The formal borrowing result is the paper's most distinctive finding: it runs
against the credit-substitution pattern documented in earlier cash-era
household evidence from El Salvador, where remittances showed no robust
association with formal credit.

**All estimates are associations, not causal effects.** The data are
cross-sectional and remittance receipt is not randomly assigned.

---

## Quick start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Obtain the microdata (see data/README.md) and place in data/raw/

# 3. Run everything
cd code
python run_all.py
```

Runs in a few seconds. Output is written to `output/` as CSV tables and PNG
figures.

If the data are missing, the code stops immediately with instructions rather
than failing obscurely partway through.

---

## Repository structure

```
.
├── code/
│   ├── config.py        Paths, control set, shared settings
│   ├── build_data.py    Loads both waves, harmonises variables
│   ├── analysis.py      Estimation; produces Tables 1-6
│   ├── figures.py       Produces Figures 1-2
│   └── run_all.py       Runs the full pipeline
├── data/
│   └── README.md        How to obtain the microdata
├── docs/
│   └── pre-analysis-note.md   Hypotheses recorded before estimation
├── output/              Generated tables and figures
├── CITATION.cff
├── LICENSE
└── requirements.txt
```

Each script can also be run on its own; `analysis.py` and `figures.py` both
load the data themselves.

---

## Data availability

The Global Findex microdata are **not redistributed in this repository**. They
are available free from the World Bank Microdata Library under its terms of
use, which do not permit republication:

- 2021 wave: [10.48529/er02-p806](https://doi.org/10.48529/er02-p806)
- 2024 wave: [10.48529/ng8v-da51](https://doi.org/10.48529/ng8v-da51)

See [`data/README.md`](data/README.md) for step-by-step download instructions.

---

## Method

Each binary outcome is modelled by weighted logistic regression on the
remittance indicator and the control set, with heteroskedasticity-robust (HC1)
standard errors. Results are reported as odds ratios and as average marginal
effects — the weighted average difference in predicted probability between
receipt and non-receipt, holding each respondent's other characteristics at
their observed values.

Controls: gender, age, age squared, education, within-country income quintile,
workforce participation, urban residence, mobile phone ownership.

To test whether the association changed over time, the waves are pooled with a
year indicator and a remittance-by-year interaction.

**Pre-registration.** Hypotheses, variable definitions, the control set, three
heterogeneity splits, and the robustness battery were recorded in a
pre-analysis note dated 18 July 2026, before any computation of outcomes by
remittance status. The note is in [`docs/`](docs/pre-analysis-note.md).
Deviations are disclosed in the paper where they occur, and the exploratory
saving-interaction result is labelled as such.

**Robustness.** Probit in place of logit; coding "don't know" and "refused" as
negative responses rather than excluding them; and a wallet-inclusive
definition of formal saving.

---

## Two notes for anyone extending this

**Sample consistency in Table 1.** Nineteen respondents in the 2024 wave have
missing remittance status. All three columns of Table 1 are restricted to the
981 with known status, matching the regression sample. Without this
restriction, the full-sample column would average over 1,000 respondents while
the subgroup columns cover 981 — which can place the full-sample figure outside
the range of its own subgroups. The published country aggregates (72.3 percent
account ownership, 67.5 percent digital payment use) are computed on the full
1,000 and are reported separately in Section 4 as a replication check.

**Subgroup estimates are not subgroup differences.** Table 4 reports larger
associations for women than men. Table 5 reports the formal interaction tests,
and none reaches conventional significance (p = 0.111 for account ownership).
With roughly 1,000 observations the study is underpowered to establish
differences of this magnitude. The subgroup patterns are reported as
suggestive and hypothesis-generating, not established.

---

## Citation

```bibtex
@techreport{shakirov2026remittances,
  author = {Shakirov, Bektur},
  title  = {Remittances and Digital Financial Inclusion in Kyrgyzstan:
            Micro-Level Evidence from the Global Findex 2025},
  year   = {2026},
  type   = {Working paper}
}
```

GitHub renders a "Cite this repository" button from `CITATION.cff`.

---

## Use of AI tools

AI tools (Anthropic's Claude) were used for coding assistance, statistical
computation under the author's direction, and language editing. All research
design decisions, source verification, interpretation, and conclusions are the
author's own. This mirrors the disclosure in the paper's acknowledgments.

---

## License

Code and documentation: MIT (see [`LICENSE`](LICENSE)).
The license does not extend to the Findex microdata, which are governed by the
World Bank Microdata Library terms of use.

## Contact

Bektur Shakirov — shakirovbektur12@gmail.com

Corrections and issues are welcome. If you find an error in the code or a
discrepancy with the paper, please open an issue.
