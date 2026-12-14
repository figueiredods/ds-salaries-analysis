"""Loading, cleaning and validation shared by every analysis script."""
import pandas as pd

import config


def clean_salaries(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """
    Removes exact duplicate records and keeps only full-time contracts.
    Returns the clean DataFrame and a report with the rows removed at each step.
    """
    report = {'raw_rows': len(df)}

    before = len(df)
    df = df.drop_duplicates()
    report['duplicates_removed'] = before - len(df)

    before = len(df)
    df = df[df['employment_type'] == config.EMPLOYMENT_TYPE]
    report['non_full_time_removed'] = before - len(df)

    report['clean_rows'] = len(df)
    return df.reset_index(drop=True), report


def load_salaries(with_report: bool = False):
    """Loads ds_salaries.csv and applies `clean_salaries`."""
    raw = pd.read_csv(config.SALARIES_CSV, index_col=0)
    df, report = clean_salaries(raw)
    return (df, report) if with_report else df


def load_iso_table() -> pd.Series:
    """
    Returns a Series mapping ISO 3166 alpha-2 code -> country name.
    'keep_default_na=False' prevents pandas from reading 'NA' (Namibia) as a missing value.
    """
    iso = pd.read_csv(config.ISO_CSV, keep_default_na=False)
    if (iso['Code'].str.strip() == '').any() or (iso['Name'].str.strip() == '').any():
        raise ValueError("ISO table has empty country codes or names.")
    if iso['Code'].duplicated().any():
        raise ValueError("ISO table has duplicated country codes.")
    return iso.set_index('Code')['Name']


def add_country_names(df: pd.DataFrame, iso: pd.Series) -> pd.DataFrame:
    """Adds residence/company country names and fails loudly if any code is not in the ISO table."""
    df = df.copy()
    df['residence_country'] = df['employee_residence'].map(iso)
    df['company_country'] = df['company_location'].map(iso)
    unmapped = set(df.loc[df['residence_country'].isna(), 'employee_residence']) | \
        set(df.loc[df['company_country'].isna(), 'company_location'])
    if unmapped:
        raise ValueError(f"Country codes missing from the ISO table: {sorted(unmapped)}")
    return df


def summarize(df: pd.DataFrame, by, order=None) -> pd.DataFrame:
    """Salary count / median / mean by group (median is the headline metric: salaries are right-skewed)."""
    out = df.groupby(by)['salary_in_usd'].agg(['count', 'median', 'mean'])
    return out.reindex(order) if order is not None else out
