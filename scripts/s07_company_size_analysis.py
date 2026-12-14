# Imports
import pandas as pd

import config
from scripts.data_loading import load_salaries, summarize

SIZE_ORDER = list(config.COMPANY_SIZE_LABELS.values())


def summarize_by_company_size(df: pd.DataFrame) -> pd.DataFrame:
    """Count / median / mean salary by company size (S, M, L), plus the median change vs the previous size."""
    df = df.assign(company_size_desc=df['company_size'].map(config.COMPANY_SIZE_LABELS))
    summary = summarize(df, 'company_size_desc', SIZE_ORDER)
    summary['Absolute_Difference'] = summary['median'].diff()
    summary['Percentage_Variation'] = summary['median'].pct_change() * 100
    return summary


def main():
    df_summary = summarize_by_company_size(load_salaries())

    print("\n" + "~" * 80)
    print("=== SALARY ANALYSIS BY COMPANY SIZE (FULL-TIME) ===")
    print("~" * 80)
    print(f"{'Company Size':<20} | {'n':>4} | {'Median Salary':<14} | {'Mean Salary':<14} | {'Median change':<20}")
    print("~" * 80)

    for size, row in df_summary.iterrows():
        if pd.isna(row['Absolute_Difference']):
            change_str = "-"
        else:
            change_str = f"{row['Absolute_Difference']:+,.2f} ({row['Percentage_Variation']:+.1f}%)"
        print(f"{size:<20} | {int(row['count']):>4} | ${row['median']:>12,.2f} | ${row['mean']:>12,.2f} | {change_str}")

    print("~" * 80 + "\n")


if __name__ == '__main__':
    main()
