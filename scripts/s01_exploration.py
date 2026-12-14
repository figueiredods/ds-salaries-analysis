# Imports
import pandas as pd

import config
from scripts.data_loading import clean_salaries


def main():
    # 1. Load raw dataset and apply the cleaning rules
    raw = pd.read_csv(config.SALARIES_CSV, index_col=0)
    df, report = clean_salaries(raw)

    # 2. Display the first 5 rows
    print(" --- FIRST ROWS --- ")
    print(raw.head())

    # 3. DataFrame Information and Statistics
    print("\n --- DATAFRAME INFO --- ")
    raw.info()

    print("\n --- DATA CLEANING REPORT --- ")
    print(f"Raw rows                 : {report['raw_rows']:>4}")
    print(f"Exact duplicates removed : {report['duplicates_removed']:>4}")
    print(f"Non full-time removed    : {report['non_full_time_removed']:>4}  "
          f"(types: {raw['employment_type'].value_counts().to_dict()})")
    print(f"Clean rows               : {report['clean_rows']:>4}")

    print("\n --- SALARY STATISTICS (CLEAN DATA) --- ")
    print(df['salary_in_usd'].describe().map(lambda x: f'$ {x:,.2f}'))

    # 4. Distinct job titles
    job_title_counts = df["job_title"].value_counts()
    print(f"\n --- TOTAL DISTINCT JOB TITLES: {df['job_title'].nunique()} --- ")
    print("\n --- TOP 5 JOB TITLES (COUNT PER JOB) ---")
    print(job_title_counts.head())

    # 5. Global median and average salary in USD
    print(f"\n --- GLOBAL MEDIAN SALARY (USD $): {df['salary_in_usd'].median():,.2f} ---")
    print(f" --- GLOBAL AVERAGE SALARY (USD $): {df['salary_in_usd'].mean():,.2f} ---")

    # 6. Median salary by year (data mixes 2020-2022, no inflation adjustment)
    print("\n --- MEDIAN SALARY BY WORK YEAR --- ")
    print(df.groupby('work_year')['salary_in_usd'].agg(['count', 'median']))

    # 7. Highest and Lowest salary with their respective job titles
    highest = df.loc[df['salary_in_usd'].idxmax()]
    lowest = df.loc[df['salary_in_usd'].idxmin()]
    print(f"\n --- HIGHEST SALARY (USD $): ${highest['salary_in_usd']:,.2f} | {highest['job_title']} ---")
    print(f" --- LOWEST SALARY (USD $): ${lowest['salary_in_usd']:,.2f} | {lowest['job_title']} ---\n")


if __name__ == "__main__":
    main()
