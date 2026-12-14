# Imports
import pandas as pd

import config
from scripts.data_loading import load_salaries

MODEL_COLUMNS = list(config.WORK_MODEL_LABELS.values())


def tables_by_job(df: pd.DataFrame, top_n: int = 4) -> dict[str, dict[str, pd.DataFrame]]:
    """
    For the `top_n` most frequent job titles, returns two experience x work-model tables:
      - 'median': median salary, with cells of fewer than MIN_GROUP_SIZE records set to NaN
      - 'count' : number of records in each cell
    """
    df = df.assign(work_model=df['remote_ratio'].map(config.WORK_MODEL_LABELS))
    top_jobs = df['job_title'].value_counts().head(top_n).index.tolist()

    tables = {}
    for job in top_jobs:
        grouped = df[df['job_title'] == job].groupby(['experience_level', 'work_model'])['salary_in_usd']
        shape = dict(index=config.EXPERIENCE_ORDER, columns=MODEL_COLUMNS)
        counts = grouped.size().unstack().reindex(**shape).fillna(0).astype(int)
        medians = grouped.median().unstack().reindex(**shape)
        tables[job] = {'median': medians.where(counts >= config.MIN_GROUP_SIZE), 'count': counts}
    return tables


def main():
    print("\n" + "=" * 75)
    print("=== MEDIAN SALARY BY JOB TITLE, EXPERIENCE & WORK MODEL (USD $) ===")
    print(f"=== cells with n < {config.MIN_GROUP_SIZE} are hidden ('-') ===")
    print("=" * 75 + "\n")

    for job, tables in tables_by_job(load_salaries()).items():
        print(f"📌 JOB TITLE: {job.upper()}")
        print("-" * 75)
        medians, counts = tables['median'], tables['count']
        cells = pd.DataFrame(
            [[f'$ {m:,.0f} (n={c})' if pd.notna(m) else f'- (n={c})' for m, c in zip(medians.loc[lvl], counts.loc[lvl])]
             for lvl in medians.index],
            index=[config.EXPERIENCE_LABELS[lvl] for lvl in medians.index], columns=medians.columns)
        print(cells)
        print("\n" + "." * 75 + "\n")


if __name__ == '__main__':
    main()
