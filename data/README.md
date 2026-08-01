# Obtaining the data

**The Global Findex microdata are not included in this repository.** They are
distributed by the World Bank Microdata Library under terms of use that do not
permit redistribution. Download them yourself using the instructions below.
Both datasets are free and openly accessible; registration and a brief
statement of research purpose are required.

## What you need

| Wave | Dataset | DOI |
|---|---|---|
| 2021 | Global Findex Database 2021, Kyrgyz Republic microdata (`KGZ_2021_FINDEX_v02_M`) | [10.48529/er02-p806](https://doi.org/10.48529/er02-p806) |
| 2024 | Global Findex Database 2025, Kyrgyz Republic microdata (`KGZ_2024_FINDEX_v02_M`) | [10.48529/ng8v-da51](https://doi.org/10.48529/ng8v-da51) |

## Steps

1. Open each DOI above. Each resolves to its dataset page in the World Bank
   Microdata Library.
2. Create a free account if you do not have one, and request access. Access is
   granted for research use under the Library's terms.
3. Download the country-level microdata files.
4. Place them in this directory, in a subfolder named `raw/`:

```
data/
└── raw/
    ├── micro_kgz.dta
    └── Findex_Microdata_2025_updateKyrgyz_Republic.csv
```

5. If your downloads have different filenames, either rename them to match or
   edit the two `FILE_2021` and `FILE_2024` lines in `code/config.py`. Nothing
   else needs changing.

The 2021 wave is read from Stata format and the 2024 wave from CSV, matching how
each is distributed. If you receive different formats, adjust the two read
statements in `code/build_data.py`.

## Codebooks

Each dataset page also provides a codebook and the questionnaire. These are
worth consulting for the exact question wording behind each variable, and for
the definitions of the constructed indicators (`account`, `anydigpayment`)
used here as outcomes.

## A note on variable naming across waves

Three variables are named differently in the two waves. The code harmonises
them, but they are listed here because anyone extending this work will meet
them:

| Concept | 2021 wave | 2024 wave |
|---|---|---|
| Domestic remittance receipt | `fin28` | `fh2` |
| Urbanicity | `urbanicity_f2f` | `urbanicity` |
| Mobile phone ownership | `mobileowner` | `con1` |

Both codebooks code urbanicity identically (1 = rural, 2 = urban) and cite the
same OECD-EU classification approach. The measured rural share nonetheless
differs substantially between waves (42.5 percent in 2021 against 75.8 percent
in 2024). This is discussed as a declared limitation in Section 4 of the paper;
urbanicity is controlled throughout and subgroup results are reported separately
for rural and urban respondents.
