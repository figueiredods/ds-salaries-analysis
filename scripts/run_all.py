"""Runs every chart script and rebuilds the README."""
from scripts import (
    s03_salary_exp_chart,
    s05_country_salary_chart,
    s06_us_offshore_chart,
    s08_company_size_chart,
    s10_remote_inperson_chart,
    s11_generate_readme,
)


def run_all() -> None:
    for module in (s03_salary_exp_chart, s05_country_salary_chart, s06_us_offshore_chart,
                   s08_company_size_chart, s10_remote_inperson_chart, s11_generate_readme):
        module.main()


if __name__ == '__main__':
    run_all()
