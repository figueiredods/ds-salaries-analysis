# Imports
import matplotlib.pyplot as plt

import config
from scripts.data_loading import load_salaries
from scripts.s02_salary_exp_analysis import summarize_by_experience


def main():
    df_summary = summarize_by_experience(load_salaries())
    labels = [f"{config.EXPERIENCE_LABELS[level]}\n(n = {int(n)})" for level, n in df_summary['count'].items()]

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(labels, df_summary['median'], color='#2b5c8f')
    ax.bar_label(bars, labels=[f'${v:,.0f}' for v in df_summary['median']], padding=3, fontsize=9)

    ax.set_title('Median Salary by Experience Level (full-time)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Median Annual Salary (USD $)', fontsize=10)
    ax.yaxis.set_major_formatter('$ {x:,.0f}')
    ax.set_ylim(0, df_summary['median'].max() * 1.15)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)

    plt.tight_layout()
    plt.savefig(config.EXPERIENCE_CHART, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"\n✅ Experience Chart saved to: {config.EXPERIENCE_CHART}\n")


if __name__ == "__main__":
    main()
