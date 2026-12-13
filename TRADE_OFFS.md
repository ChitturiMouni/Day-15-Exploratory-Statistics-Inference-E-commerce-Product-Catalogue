# Trade-offs Report

- Synthetic benchmark vs live data: guarantees exactly 15,000 reproducible rows, but conclusions are illustrative and should not be treated as business findings.
- Median imputation: simple and resistant to extreme values, but may compress variation and alter correlations.
- One-way ANOVA: familiar and efficient, but assumes independent observations, approximate normality within groups and comparable variances.
- PNG charts: convenient for reports, but less editable than vector formats.
- Local CSV input: avoids network/security dependencies, but requires users to obtain and validate source data separately.
- No post-hoc test: keeps scope focused; a significant omnibus ANOVA requires follow-up pairwise analysis to locate differences.
