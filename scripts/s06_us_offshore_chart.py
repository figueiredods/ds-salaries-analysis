# Imports
import matplotlib.pyplot as plt
import numpy as np

import config
from scripts.data_loading import load_salaries
from scripts.s04_geographic_analysis import prepare_geo, us_offshore_by_experience, us_offshore_summary

COLORS = {'local': '#2b5c8f', 'offshore': '#e67e22'}


def main():
    df = prepare_geo(load_salaries())
    overall = us_offshore_summary(df)
    by_level = us_offshore_by_experience(df)
    comparable = by_level[by_level['comparable']]

    # Groups: all levels (raw) + each comparable experience level
    groups = ['All levels\n(raw)'] + [config.EXPERIENCE_LABELS[level] for level in comparable.index]
    local = [overall['median'].iloc[0]] + list(comparable['median_local'])
    offshore = [overall['median'].iloc[1]] + list(comparable['median_offshore'])
    n_local = [int(overall['count'].iloc[0])] + list(comparable['count_local'])
    n_offshore = [int(overall['count'].iloc[1])] + list(comparable['count_offshore'])

    x = np.arange(len(groups))
    width = 0.38
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for offset, values, counts, key, label in [(-width / 2, local, n_local, 'local', 'USA (Local)'),
                                               (width / 2, offshore, n_offshore, 'offshore', 'Offshore')]:
        bars = ax.bar(x + offset, values, width, label=label, color=COLORS[key])
        ax.bar_label(bars, labels=[f'${v:,.0f}\nn = {n}' for v, n in zip(values, counts)],
                     padding=3, fontsize=9, color='#1d3557')

    ax.set_title('Median Salary in US Companies: Local vs. Offshore', fontsize=12, fontweight='bold', pad=15,
                 color='#1d3557')
    ax.set_xticks(x)
    ax.set_xticklabels(groups, fontsize=10)
    ax.set_ylabel('Median Salary (USD $)', fontsize=11, fontweight='bold', labelpad=10)
    ax.set_ylim(0, max(local + offshore) * 1.25)
    ax.yaxis.set_major_formatter('${x:,.0f}')
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)
    ax.legend(frameon=False)
    for spine in ['top', 'right', 'left']:
        ax.spines[spine].set_visible(False)
    fig.text(0.01, -0.02, f"Experience levels where either group has n < {config.MIN_GROUP_SIZE} are omitted.",
             fontsize=8, color='gray')

    plt.tight_layout()
    plt.savefig(config.OFFSHORE_CHART, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"\n✅ Chart saved successfully to: {config.OFFSHORE_CHART}\n")


if __name__ == '__main__':
    main()
