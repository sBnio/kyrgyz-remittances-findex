# Pre-Analysis Note — Design locked before results
**Study:** Remittances and Digital Financial Inclusion in Kyrgyzstan: Micro-Level Evidence from the Global Findex 2025
**Author:** Bektur Shakirov · **Design locked:** July 18, 2026 (before any outcome-by-regressor analysis)
**Data:** World Bank Global Findex microdata, Kyrgyz Republic — 2021 wave (n=1,000) and 2024 wave (n=1,000); nationally representative adult samples; all statistics survey-weighted (wgt).

## 1. Research question
Are adults in Kyrgyzstan who receive domestic remittances more likely to own and use digital financial services than comparable non-recipients — and did this relationship strengthen between 2021 and 2024, a period of rapid payment digitalization?

## 2. Hypotheses (directions committed before analysis)
- **H1:** Remittance receipt is positively associated with account ownership. *Reason:* money arriving through formal/digital channels pulls recipients into the account system (channel effect).
- **H2:** Remittance receipt is positively associated with making or receiving digital payments. *Reason:* habit spillover from digital transfer receipt to other digital use.
- **H3:** The remittance–inclusion association strengthened from 2021 to 2024. *Reason:* the national QR/wallet infrastructure boom lowered the cost of receiving digitally.
- **Secondary (2024 only):** international remittance receipt (fh2a) shows associations in the same direction as H1–H2.

## 3. Variables (verified against both microdata codebooks)
- **Outcomes:** account (constructed 0/1, both waves); anydigpayment (constructed 0/1, both waves); formal saving = fin17a (both waves); formal borrowing = fin22a (both waves).
- **Key regressor:** received domestic remittances = fh2 (2024) / fin28 (2021) — identical question wording across waves. International = fh2a (2024 only).
- **Controls:** female, age, age², educ, inc_q, emp_in, urban/rural (urbanicity 2024 / urbanicity_f2f 2021), mobile phone ownership (con1 2024 / mobileowner 2021).
- **Missing data:** "Don't know"/"Refused" recoded per each variable's own codes and excluded from that variable's analysis; N reported in every table. (Audit shows these are <2% on key items.)

## 4. Estimation
Weighted logistic regressions of each outcome on the remittance indicator plus controls; robust standard errors; results reported as odds ratios and average marginal effects. H3 tested in a pooled 2021+2024 model with a year dummy and remittance×year interaction. Descriptive tables precede all models.

## 5. Pre-committed heterogeneity (nothing beyond this list)
By gender; by urban/rural; by income (quintiles 1–2 vs 3–5).

## 6. Known data issue, declared in advance
The weighted rural share differs sharply across waves (42.5% in 2021 vs 75.8% in 2024) despite both codebooks citing the same OECD-EU classification. Handling: investigate mode/classification differences; control for urbanicity in all models; interpret pooled wave comparisons cautiously; document in limitations. Advisor guidance welcome on this point specifically.

## 7. Honesty clauses
Cross-sectional data; remittance receipt is not randomly assigned (selection into migration and sending); all estimates are **associations, not causal effects**, and will be described only as such. Null or weak results will be reported plainly. No subgroup analysis beyond §5. Robustness: probit instead of logit; alternative formal-saving definition including mobile-money saving (fin17a1/fin17b); complete-case vs recoded missing.

## 8. Outputs
Working paper (~5,000–6,000 words) posted to SSRN; submission to 2–3 undergraduate research journals/conferences with faculty advisor named; replication code preserved.

*Design finalized before running any outcome-by-remittance statistic. Any post-hoc deviation from this note will be disclosed in the paper.*
