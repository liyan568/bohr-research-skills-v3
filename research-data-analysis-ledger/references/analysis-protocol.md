# Analysis Protocol

## 1. Data profiling checklist

For each table/file:

- row count, column count, column names, inferred types
- missing count/rate per column, blank vs NA vs sentinel values
- exact duplicate rows and duplicate key candidates
- numeric summaries: n, mean, median, SD, quartiles, min, max
- categorical level counts, rare labels, inconsistent spelling/case/whitespace
- impossible values suggested by task/data dictionary (negative sizes, out-of-range percentages/classes)
- outlier flags via IQR (outside Q1-1.5*IQR / Q3+1.5*IQR) and/or z-score; treat as exploratory, not automatically errors
- class balance for classification tasks, group sizes for comparisons

## 2. Cleaning rules

Record each rule in order with a rule_id, description, rows_before, rows_after, affected, reason, and code line/section.

Common valid rules:
- trim whitespace / normalize category spelling if documented;
- coerce numeric columns; report non-convertible values as missing/failed;
- exact duplicate handling only after checking key/repeat-measure semantics;
- missing-value handling by variable (complete-case per analysis vs explicit imputation; never silent 0);
- outlier action only with justification + sensitivity result.

Never:
- drop rows silently;
- replace missing with 0 without domain justification;
- change units without recording conversion formula;
- merge repeated measures into independent rows.

## 3. Test selection guide

| Design | Assumptions / checks | Default test | Effect size / uncertainty |
|---|---|---|---|
| 2 independent groups, continuous | normality per group (Shapiro), variance (Levene), n>=3 | Welch t-test if approx normal; Mann-Whitney U if not | mean diff with 95% CI / rank-biserial or Hodges-Lehmann |
| >2 independent groups, continuous | normality, variance, n | Welch ANOVA or classical ANOVA if assumptions; Kruskal-Wallis if not | eta-squared / epsilon-squared; pairwise with correction |
| paired/repeated measures | pair differences normality/symmetry | paired t / Wilcoxon signed-rank | mean paired diff CI / rank-biserial |
| categorical association | expected cell counts | chi-square if expected>=5; Fisher exact for 2x2 low counts | Cramér's V / odds ratio with CI |
| two continuous variables | linearity, outliers | Pearson if approx bivariate normal; Spearman otherwise | r/rho with CI, n |
| multi-predictor regression | linearity, residual normality/heteroscedasticity, influence, multicollinearity | OLS / robust regression as appropriate | coefficients with CI, R²/adj-R², RMSE |

Rules:
- state why a test was chosen;
- if assumptions fail, report the check and switch to a named robust/nonparametric alternative;
- report exact p where feasible, test statistic, df and n;
- if running multiple tests, report raw and adjusted p (Holm or BH) and identify primary vs exploratory;
- p>0.05 is not proof of equivalence; report effect and CI;
- observational association is not causation.

## 4. Visualization rules

- continuous by group: box/violin + jittered points, or mean with 95% CI; state error-bar definition and n;
- correlation: scatter with regression/trend line and r/rho;
- distribution: histogram/density or boxplot with units;
- categorical: grouped/stacked bars with counts and denominators;
- regression: observed vs predicted and residual plot;
- classification: confusion matrix with counts + per-class metrics when requested;
- always label axes with units; do not hide zero or truncate axes to exaggerate differences;
- save readable PNG + SVG; record plotting script.

## 5. Report number traceability

Every numeric claim in report should be lookup-able in `result.json` (same rounded value) and traceable to code. Avoid manual retyping by generating report sections from result dictionaries programmatically where practical.