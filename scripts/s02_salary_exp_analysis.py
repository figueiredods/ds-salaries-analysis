# Imports
import pandas as pd

import config
from scripts.data_loading import load_salaries, summarize


def summarize_by_experience(df: pd.DataFrame) -> pd.DataFrame:
    """Count, median and mean salary per experience level, plus the median increase vs the previous level."""
    summary = summarize(df, 'experience_level', config.EXPERIENCE_ORDER)
    summary['Absolute_Increase'] = summary['median'].diff()
    summary['Percentage_Increase'] = summary['median'].pct_change() * 100
    return summary


def main():
    df_summary = summarize_by_experience(load_salaries())

    print("\n" + "=" * 86)
    print(f"{'Experience Level':<20} | {'n':>4} | {'Median Salary':<14} | {'Mean Salary':<14} | "
          f"{'Median increase vs previous':<27}")
    print("=" * 86)

    for level, row in df_summary.iterrows():
        if pd.isna(row["Absolute_Increase"]):
            increase_str = "-" * 10
        else:
            increase_str = f"+ ${row['Absolute_Increase']:>10,.2f}  (+ {row['Percentage_Increase']:.1f}%)"
        print(f"{config.EXPERIENCE_LABELS[level]:<20} | {int(row['count']):>4} | ${row['median']:>12,.2f} | "
              f"${row['mean']:>12,.2f} | {increase_str}")

    print("-" * 86 + "\n")


if __name__ == "__main__":
    main()
