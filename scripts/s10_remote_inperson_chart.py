# Imports
import matplotlib.pyplot as plt
import numpy as np

import config
from scripts.data_loading import load_salaries
from scripts.s09_remote_inperson_analysis import MODEL_COLUMNS, tables_by_job

COLORS = {'In-person': '#2b5c8f', 'Hybrid': '#e67e22', 'Remote': '#2ca02c'}
X_LABELS = ['Junior', 'Mid-level', 'Senior', 'Executive']


def main():
    tables = tables_by_job(load_salaries())

    fig, axes = plt.subplots(2, 2, figsize=(14, 10), sharey=True)
    x = np.arange(len(X_LABELS))
    width = 0.25

    for ax, (job, job_tables) in zip(axes.flatten(), tables.items()):
        medians, counts = job_tables['median'], job_tables['count']
        for offset, model in zip((-width, 0, width), MODEL_COLUMNS):
            bars = ax.bar(x + offset, medians[model].fillna(0), width, label=model, color=COLORS[model])
            ax.bar_label(bars, labels=[f'n={n}' if n >= config.MIN_GROUP_SIZE else '' for n in counts[model]],
                         padding=2, fontsize=7, color='#1d3557')

        ax.set_title(f"{job} (n = {int(counts.values.sum())})", fontsize=12, fontweight='bold', color='#1d3557', pad=10)
        ax.set_xticks(x)
        ax.set_xticklabels(X_LABELS, fontsize=9, fontweight='bold')
        ax.yaxis.set_major_formatter('${x:,.0f}')
        ax.grid(axis='y', linestyle='--', alpha=0.5)
        ax.set_axisbelow(True)
        for spine in ['top', 'right', 'left']:
            ax.spines[spine].set_visible(False)

    handles, labels = axes.flatten()[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, 0.98), ncol=3, fontsize=11, frameon=False)
    fig.suptitle('Median Salary by Job Title, Experience Level & Work Model', fontsize=15, fontweight='bold',
                 color='#1d3557', y=1.02)
    fig.text(0.5, -0.01, f"Cells with fewer than {config.MIN_GROUP_SIZE} records are not shown.",
             ha='center', fontsize=9, color='gray')

    plt.tight_layout()
    plt.savefig(config.REMOTE_CHART, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"\n✅ 2x2 Panel chart saved successfully to: {config.REMOTE_CHART}\n")


if __name__ == '__main__':
    main()
