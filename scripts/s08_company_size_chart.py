# Imports
import matplotlib.pyplot as plt

import config
from scripts.data_loading import load_salaries
from scripts.s07_company_size_analysis import summarize_by_company_size


def main():
    df_summary = summarize_by_company_size(load_salaries())
    labels = [f"{size}\n(n = {int(n)})" for size, n in df_summary['count'].items()]
    salaries = df_summary['median'].values

    fig, ax = plt.subplots(figsize=(8, 5.5))
    bars = ax.bar(labels, salaries, color='#2b5c8f', width=0.5)
    ax.bar_label(bars, labels=[f'${v:,.0f}' for v in salaries], padding=5,
                 fontsize=10, fontweight='bold', color='#1d3557')

    ax.set_title('Median Salary by Company Size (full-time)', fontsize=12, fontweight='bold', pad=15,
                 color='#1d3557')
    ax.set_xlabel('Company Size', fontsize=11, fontweight='bold', labelpad=10)
    ax.set_ylabel('Median Salary (USD $)', fontsize=11, fontweight='bold', labelpad=10)
    ax.set_ylim(0, float(salaries.max()) * 1.18)
    ax.yaxis.set_major_formatter('${x:,.0f}')
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)
    for spine in ['top', 'right', 'left']:
        ax.spines[spine].set_visible(False)

    plt.tight_layout()
    plt.savefig(config.COMPANY_SIZE_CHART, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"\n✅ Chart saved successfully to: {config.COMPANY_SIZE_CHART}\n")


if __name__ == '__main__':
    main()
