# Imports
import pandas as pd

import config
from scripts.data_loading import add_country_names, load_iso_table, load_salaries, summarize

LOCATION_LABELS = {False: 'USA (Local)', True: 'Offshore'}


def prepare_geo(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds country names and the 'offshore' flag.
    Offshore = the employee lives in a different country from the company (it does not look at remote_ratio).
    """
    df = add_country_names(df, load_iso_table())
    df['offshore'] = df['employee_residence'] != df['company_location']
    return df


def us_offshore_summary(df: pd.DataFrame) -> pd.DataFrame:
    """US companies only: count / median / mean salary of local vs offshore employees."""
    us = df[df['company_location'] == 'US']
    return summarize(us, 'offshore', [False, True]).rename(index=LOCATION_LABELS)


def us_offshore_by_experience(df: pd.DataFrame) -> pd.DataFrame:
    """
    US companies only: median salary of local vs offshore employees **within each experience level**,
    so that the comparison is not driven by the different seniority mix of the two groups.
    Levels where either group has fewer than MIN_GROUP_SIZE records are flagged as not comparable.
    """
    us = df[df['company_location'] == 'US']
    table = (us.groupby(['experience_level', 'offshore'])['salary_in_usd']
               .agg(['count', 'median'])
               .unstack('offshore')
               .reindex(config.EXPERIENCE_ORDER))
    table.columns = [f"{stat}_{'offshore' if off else 'local'}" for stat, off in table.columns]
    table[['count_local', 'count_offshore']] = table[['count_local', 'count_offshore']].fillna(0).astype(int)
    table['comparable'] = table[['count_local', 'count_offshore']].min(axis=1) >= config.MIN_GROUP_SIZE
    table['gap_pct'] = (table['median_local'] / table['median_offshore'] - 1) * 100
    table.loc[~table['comparable'], 'gap_pct'] = float('nan')
    return table


def country_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Count / median / mean salary by country of residence, for countries with at least MIN_GROUP_SIZE records."""
    return (summarize(df, 'residence_country')
            .query('count >= @config.MIN_GROUP_SIZE')
            .sort_values(by='median', ascending=False))


def main():
    df = prepare_geo(load_salaries())

    print("\n" + "~" * 70)
    print("=== US COMPANIES: LOCAL VS OFFSHORE (ALL LEVELS) ===")
    print("~" * 70)
    summary = us_offshore_summary(df)
    for location, row in summary.iterrows():
        print(f"{location:<15} | n = {int(row['count']):>3} | median ${row['median']:>11,.2f} | mean ${row['mean']:>11,.2f}")
    gap = summary['median'].iloc[0] / summary['median'].iloc[1] - 1
    print(f"Raw median gap: +{gap:.1%} (mixes different seniority profiles)")

    print("\n=== US COMPANIES: LOCAL VS OFFSHORE BY EXPERIENCE LEVEL ===")
    by_level = us_offshore_by_experience(df)
    for level, row in by_level.iterrows():
        gap_str = f"+{row['gap_pct']:.1f}%" if row['comparable'] else f"n < {config.MIN_GROUP_SIZE}, not comparable"
        print(f"{config.EXPERIENCE_LABELS[level]:<18} | local n = {row['count_local']:>3} | "
              f"offshore n = {row['count_offshore']:>2} | gap: {gap_str}")
    print("~" * 70 + "\n")

    print(f"=== SALARY BY RESIDENCE COUNTRY (COUNT >= {config.MIN_GROUP_SIZE}) ===")
    countries = country_summary(df)
    print(countries.assign(count=countries['count'].astype(int),
                           median=countries['median'].map('$ {:,.2f}'.format),
                           mean=countries['mean'].map('$ {:,.2f}'.format)))


if __name__ == '__main__':
    main()
