# Imports
import matplotlib.pyplot as plt

import config
from scripts.data_loading import load_salaries
from scripts.s04_geographic_analysis import country_summary, prepare_geo


def main():
    # Sort from lowest to highest for horizontal bar chart display
    df_countries = country_summary(prepare_geo(load_salaries())).sort_values(by='median', ascending=True)
    labels = [f"{country} (n = {int(n)})" for country, n in df_countries['count'].items()]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(labels, df_countries['median'], color='#2b5c8f', height=0.6)
    ax.bar_label(bars, labels=[f'${v:,.0f}' for v in df_countries['median']], padding=6,
                 fontsize=9, fontweight='bold', color='#1d3557')

    ax.set_title(f'Median Salary by Country of Residence (n ≥ {config.MIN_GROUP_SIZE})',
                 fontsize=13, fontweight='bold', pad=15, color='#1d3557')
    ax.set_xlabel('Median Annual Salary (USD $)', fontsize=11, fontweight='bold', labelpad=10)
    ax.set_ylabel('Country of Residence', fontsize=11, fontweight='bold', labelpad=10)

    ax.set_xlim(0, df_countries['median'].max() * 1.15)
    ax.xaxis.set_major_formatter('${x:,.0f}')
    ax.grid(axis='x', linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)
    for spine in ['top', 'right']:
        ax.spines[spine].set_visible(False)

    plt.tight_layout()
    plt.savefig(config.COUNTRY_CHART, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"\n✅ Chart successfully saved to: {config.COUNTRY_CHART}\n")


if __name__ == '__main__':
    main()
