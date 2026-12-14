"""Builds README.md from the current data, so no number in it is typed by hand."""
import config
from scripts.data_loading import load_salaries
from scripts.s02_salary_exp_analysis import summarize_by_experience
from scripts.s04_geographic_analysis import prepare_geo, us_offshore_by_experience, us_offshore_summary
from scripts.s07_company_size_analysis import summarize_by_company_size

CHARTS = [config.EXPERIENCE_CHART, config.COUNTRY_CHART, config.OFFSHORE_CHART,
          config.COMPANY_SIZE_CHART, config.REMOTE_CHART]


def usd(value: float) -> str:
    return f"${value:,.0f}"


def experience_lines(summary) -> str:
    lines = []
    for level, row in summary.iterrows():
        change = '' if level == 'EN' else f" ({row['Percentage_Increase']:+.1f}% vs previous level)"
        lines.append(f"  * **{config.EXPERIENCE_LABELS[level]}** — median {usd(row['median'])}, "
                     f"mean {usd(row['mean'])}, n = {int(row['count'])}{change}")
    return "\n".join(lines)


def offshore_lines(by_level) -> str:
    lines = []
    for level, row in by_level.iterrows():
        label = config.EXPERIENCE_LABELS[level]
        if row['comparable']:
            lines.append(f"    * **{label}**: local {usd(row['median_local'])} (n = {row['count_local']}) vs offshore "
                         f"{usd(row['median_offshore'])} (n = {row['count_offshore']}) → **{row['gap_pct']:+.0f}%**")
        else:
            lines.append(f"    * {label}: not comparable (offshore n = {row['count_offshore']})")
    return "\n".join(lines)


def company_size_lines(summary) -> str:
    return "\n".join(f"  * **{size}** — median {usd(row['median'])}, n = {int(row['count'])}"
                     for size, row in summary.iterrows())


def build_readme() -> str:
    df, report = load_salaries(with_report=True)
    exp = summarize_by_experience(df)
    geo = prepare_geo(df)
    us = us_offshore_summary(geo)
    us_by_level = us_offshore_by_experience(geo)
    sizes = summarize_by_company_size(df)
    raw_gap = us['median'].iloc[0] / us['median'].iloc[1] - 1
    min_n = config.MIN_GROUP_SIZE
    offshore_remote_share = (geo.loc[(geo['company_location'] == 'US') & geo['offshore'], 'remote_ratio'] == 100).mean()

    return f"""# 📊 Data Science Job Salaries Analysis

[![CI](https://github.com/figueiredods/ds-salaries-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/figueiredods/ds-salaries-analysis/actions/workflows/ci.yml)

This repository contains an exploratory and statistical analysis of global compensation in **Data Science** and **Tech**. The objective is to map how **experience level**, **geographic location (local vs. offshore)**, **company size**, and **work model (in-person, hybrid and remote)** relate to annual salaries in US Dollars (USD).

The code is organized as small, testable functions: shared loading and validation in `scripts/data_loading.py`, centralized configuration in `config.py`, and a strict separation between analysis and chart scripts. This README is generated from the data by `scripts/s11_generate_readme.py`.

---

## 🗂️ Data Source

[Data Science Job Salaries](https://www.kaggle.com/datasets/ruchi798/data-science-job-salaries) (Kaggle) — salaries reported for 2020–2022, already converted to USD (`salary_in_usd`). See the dataset page for its license and terms of use.
Country names come from the ISO 3166 table in `data/iso_3166_data.csv`.

## 🧹 Data Cleaning

| Step | Rows |
| :--- | ---: |
| Raw records | {report['raw_rows']} |
| Exact duplicates removed | {report['duplicates_removed']} |
| Part-time, contract and freelance records removed (salaries not comparable with full-time) | {report['non_full_time_removed']} |
| **Records analyzed** | **{report['clean_rows']}** |

**Median** is the headline metric because salaries are right-skewed (a few very high salaries pull the mean up). Groups with fewer than **{min_n} records** are hidden from charts and comparisons.

---

## 📈 Key Findings

* **Analyzed sample**: {report['clean_rows']} full-time records.
* **Global median salary**: **{usd(df['salary_in_usd'].median())} / year** (mean {usd(df['salary_in_usd'].mean())}).
* **Salary by experience level**:
{experience_lines(exp)}
* **US companies — local vs. offshore employees**:
  * Raw comparison: local median {usd(us['median'].iloc[0])} (n = {int(us['count'].iloc[0])}) vs offshore {usd(us['median'].iloc[1])} (n = {int(us['count'].iloc[1])}), a {raw_gap:+.0%} gap.
  * The raw gap mixes different seniority profiles (most local employees are Senior), so the fair comparison is **within each experience level**:
{offshore_lines(us_by_level)}
  * The offshore gap holds within comparable levels, but it rests on only {int(us['count'].iloc[1])} offshore records and should be read as indicative.
* **Company size**:
{company_size_lines(sizes)}
  * Small companies pay clearly less; medium and large companies are close, with medium slightly ahead on the median.
* **Work model**: within the same job title and seniority, differences between in-person, hybrid and remote are mixed and many cells are too small to compare (see the 2x2 panel, which shows n for every bar).

---

## 🎨 Visualizations & Charts

### 1. Salary Progression by Experience Level
![Salaries by Experience](images/experience_salaries_chart.png)

---

### 2. Median Salary by Country & US Local vs. Offshore
![Median by Country](images/country_salaries_chart.png)
![US vs Offshore](images/offshore_salaries_chart.png)

---

### 3. Company Size & Work Model by Job Title
![Company Size](images/company_size_chart.png)
![Remote Model by Job Title](images/remote_chart.png)

---

## ⚠️ Limitations

* **Small sample**: {report['clean_rows']} records, and some groups (offshore employees, executives, hybrid workers) have very few observations.
* **Offshore definition**: an employee is *offshore* when their country of residence differs from the company's country; it does not use `remote_ratio` (in practice {offshore_remote_share:.0%} of them are fully remote).
* **Mixed years without inflation adjustment**: 2020, 2021 and 2022 salaries are pooled, and the share of 2022 records is the largest.
* **Self-reported, observational data**: the comparisons show associations, not causal effects.

---

## 🛠️ Technologies Used

* **Python 3.11+**
* **pandas** (data wrangling, cleaning and aggregation)
* **Matplotlib** (charts)
* **NumPy** (numerical operations)
* **pytest** and **ruff** (tests and lint), **GitHub Actions** (CI)

---

## 📁 Repository Structure

```text
ds-salaries-analysis/
│
├── .github/workflows/ci.yml       # lint + full pipeline + tests on every push
├── data/
│   ├── ds_salaries.csv            # salary records (Kaggle)
│   └── iso_3166_data.csv          # ISO country code -> country name
│
├── images/                        # charts exported by the scripts
│
├── scripts/
│   ├── data_loading.py            # loading, cleaning (duplicates, full-time) and ISO validation
│   ├── s01_exploration.py
│   ├── s02_salary_exp_analysis.py
│   ├── s03_salary_exp_chart.py
│   ├── s04_geographic_analysis.py
│   ├── s05_country_salary_chart.py
│   ├── s06_us_offshore_chart.py
│   ├── s07_company_size_analysis.py
│   ├── s08_company_size_chart.py
│   ├── s09_remote_inperson_analysis.py
│   ├── s10_remote_inperson_chart.py
│   ├── s11_generate_readme.py
│   └── run_all.py                 # runs every chart script and rebuilds the README
│
├── tests/                         # pytest suite
├── config.py                      # paths, analysis rules and category labels
├── LICENSE
├── Makefile
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

---

## 📋 Pipeline Modules (`scripts/`)

| Script | Type | Function & Responsibility |
| :--- | :--- | :--- |
| **`config.py`** *(Root)* | ⚙️ *Config* | Paths, analysis rules (`EMPLOYMENT_TYPE`, `MIN_GROUP_SIZE`) and category labels. |
| **`data_loading.py`** | 🧹 *Cleaning* | Loads the CSVs, removes duplicates and non full-time records, validates ISO codes. |
| **`s01_exploration.py`** | 🔍 *Exploration* | Structure inspection, cleaning report, salary statistics and medians by year. |
| **`s02_salary_exp_analysis.py`** | 📊 *Analysis* | Median/mean/count by experience level and median increase between levels. |
| **`s03_salary_exp_chart.py`** | 🎨 *Chart* | Median salary by experience level, with n per bar. |
| **`s04_geographic_analysis.py`** | 📊 *Analysis* | Country names, `offshore` flag, local vs. offshore overall **and within each experience level**, median by country. |
| **`s05_country_salary_chart.py`** | 🎨 *Chart* | Median salary by country of residence (n ≥ {min_n}). |
| **`s06_us_offshore_chart.py`** | 🎨 *Chart* | US companies: local vs. offshore, raw and by comparable experience level. |
| **`s07_company_size_analysis.py`** | 📊 *Analysis* | Median/mean/count by company size (`S`, `M`, `L`). |
| **`s08_company_size_chart.py`** | 🎨 *Chart* | Median salary by company size. |
| **`s09_remote_inperson_analysis.py`** | 📊 *Analysis* | Median and count by seniority and work model for the top 4 job titles. |
| **`s10_remote_inperson_chart.py`** | 🎨 *Chart* | 2x2 panel by job title, seniority and work model (cells with n < {min_n} hidden). |
| **`s11_generate_readme.py`** | 📝 *Docs* | Rebuilds this README from the data. |

---

## 💻 How to Run the Project

### 1. Install the dependencies

```bash
make install
```

### 2. Run everything (charts, README, lint and tests)

```bash
make all
```

### 3. Run a single script

Scripts are run as modules from the repository root:

```bash
python -m scripts.s04_geographic_analysis
```

Charts are saved to the `images/` folder.
"""


def main():
    config.README_PATH.write_text(build_readme(), encoding='utf-8')
    print(f"\n✅ README generated: {config.README_PATH}\n")


if __name__ == '__main__':
    main()
