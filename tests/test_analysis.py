import pandas as pd
import pytest

import config
from scripts.data_loading import add_country_names, clean_salaries, load_iso_table, load_salaries
from scripts.s04_geographic_analysis import us_offshore_by_experience
from scripts.s09_remote_inperson_analysis import tables_by_job


def record(**overrides):
    base = dict(work_year=2022, experience_level='SE', employment_type='FT', job_title='Data Scientist',
                salary=100000, salary_currency='USD', salary_in_usd=100000, employee_residence='US',
                remote_ratio=100, company_location='US', company_size='M')
    return {**base, **overrides}


def test_clean_salaries_removes_duplicates_and_non_full_time():
    df = pd.DataFrame([record(), record(), record(employment_type='PT'), record(salary_in_usd=1)])
    clean, report = clean_salaries(df)
    assert len(clean) == 2
    assert report == {'raw_rows': 4, 'duplicates_removed': 1, 'non_full_time_removed': 1, 'clean_rows': 2}


def test_iso_table_keeps_namibia():
    iso = load_iso_table()
    assert iso['NA'] == 'Namibia'


def test_unknown_country_code_raises():
    df = pd.DataFrame([record(employee_residence='XX')])
    with pytest.raises(ValueError, match='XX'):
        add_country_names(df, load_iso_table())


def test_offshore_gap_hidden_for_small_groups():
    rows = [record(experience_level='MI', salary_in_usd=100) for _ in range(5)]
    rows += [record(experience_level='MI', employee_residence='IN', salary_in_usd=50) for _ in range(5)]
    rows += [record(experience_level='SE', employee_residence='IN', salary_in_usd=50)]
    df = pd.DataFrame(rows).assign(offshore=lambda d: d['employee_residence'] != d['company_location'])
    table = us_offshore_by_experience(df)
    assert table.loc['MI', 'comparable']
    assert table.loc['MI', 'gap_pct'] == pytest.approx(100.0)
    assert not table.loc['SE', 'comparable']
    assert pd.isna(table.loc['SE', 'gap_pct'])


def test_work_model_cells_below_min_size_are_hidden():
    tables = tables_by_job(load_salaries())
    for job_tables in tables.values():
        small = (job_tables['count'] < config.MIN_GROUP_SIZE).to_numpy()
        medians = job_tables['median'].to_numpy()
        assert pd.isna(medians[small]).all()
        assert pd.notna(medians[~small]).all()


def test_real_data_is_clean():
    df = load_salaries()
    assert not df.duplicated().any()
    assert set(df['employment_type']) == {config.EMPLOYMENT_TYPE}
    add_country_names(df, load_iso_table())  # raises if any code is unmapped
