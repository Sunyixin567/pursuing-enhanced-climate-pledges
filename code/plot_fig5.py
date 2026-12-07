# Fig.5 — sector CO2 stacks (a) and EI reduction rates (b)
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from paths import INPUT_DATA, OUT_FIG
from style import apply_style

# Fig.5a column order
MODELS_A = [
    "CGEM-CESM",
    "E3METL-R",
    "GCAM-China-v6",
    "GCAM-CHN",
    "IMED|TEC",
    "REMIND-China",
    "MESSAGEix-China",
]
MODEL_LABEL = {
    "CGEM-CESM": "CGEM-CESM",
    "E3METL-R": "E3METL-R",
    "GCAM-China-v6": "GCAM-China",
    "GCAM-CHN": "GCAM-CHN",
    "IMED|TEC": "IMED|TEC",
    "REMIND-China": "REMIND-China",
    "MESSAGEix-China": "MESSAGEix-China",
}

# Fig.5b follows old script model / marker order
MODELS_B = [
    "E3METL-R",
    "REMIND-China",
    "MESSAGEix-China",
    "GCAM-China-v6",
    "GCAM-CHN",
    "IMED|TEC",
    "CGEM-CESM",
]
MARKERS_B = ["o", "s", "^", "D", "v", "p", "*"]

SCENARIOS = ["LT-LEDS", "NET-ZERO"]
YEARS = [2035, 2050, 2060]

# Bottom → top for Fig.5a stacks
SECTORS = [
    ("Electricity", "Emissions|CO2|Energy|Supply|Electricity", "#F2C94C"),
    ("Industry", "Emissions|CO2|Energy|Demand|Industry", "#C55A11"),
    ("Transport", "Emissions|CO2|Energy|Demand|Transportation", "#4C9ED9"),
    ("Building", "Emissions|CO2|Energy|Demand|Residential and Commercial", "#548235"),
]

# Old Fig.5b variable / color order
CI_VARS = [
    ("Transport", "decrease_CI_TRANSPORT", "#4C9ED9"),
    ("Building", "decrease_CI_BUILDING", "#548235"),
    ("Industry", "decrase_CI_INDUSTRY", "#C55A11"),  # typo in source data
    ("Electricity", "decrease_CI_ELECTRICITY", "#F2C94C"),
]


def _load() -> pd.DataFrame:
    return pd.read_excel(INPUT_DATA, sheet_name="Sector_indicators")


def _stacked_bars(ax, values_by_sector: dict[str, np.ndarray], years: list[int]) -> None:
    """Stack pos/neg sector values (Gt)."""
    x = np.arange(len(years), dtype=float)
    width = 0.55
    pos_bottom = np.zeros(len(years))
    neg_bottom = np.zeros(len(years))

    for name, _var, color in SECTORS:
        vals = np.asarray(values_by_sector[name], dtype=float)
        pos = np.where(np.isnan(vals), 0.0, np.where(vals >= 0, vals, 0.0))
        neg = np.where(np.isnan(vals), 0.0, np.where(vals < 0, vals, 0.0))
        ax.bar(x, pos, width, bottom=pos_bottom, color=color, edgecolor="none", zorder=2)
        ax.bar(x, neg, width, bottom=neg_bottom, color=color, edgecolor="none", zorder=2)
        pos_bottom = pos_bottom + pos
        neg_bottom = neg_bottom + neg

    ax.axhline(0, color="black", linewidth=0.8, zorder=3)
    ax.set_xticks(x)
    ax.set_xticklabels(years, fontsize=9)
    ax.set_ylim(-2, 14)
    ax.set_axisbelow(True)
    ax.grid(axis="y", linestyle="--", alpha=0.4, linewidth=0.6)
    ax.tick_params(axis="y", direction="in", labelsize=9)
    # Closed panel frame (封口)
    for spine in ("top", "right", "bottom", "left"):
        ax.spines[spine].set_visible(True)
        ax.spines[spine].set_linewidth(0.8)


def plot_5a() -> None:
    df = _load()
    fig, axes = plt.subplots(
        nrows=2,
        ncols=len(MODELS_A),
        figsize=(14.5, 6.2),
        sharex=True,
        sharey=True,
    )

    for r, scen in enumerate(SCENARIOS):
        for c, model in enumerate(MODELS_A):
            ax = axes[r, c]
            values = {}
            for name, var, _color in SECTORS:
                row = df[
                    (df["Model"] == model)
                    & (df["Scenario"] == scen)
                    & (df["Variable"] == var)
                ]
                if row.empty:
                    values[name] = np.full(len(YEARS), np.nan)
                else:
                    values[name] = np.array(
                        [float(row.iloc[0][y]) / 1000.0 for y in YEARS]
                    )
            _stacked_bars(ax, values, YEARS)
            if r == 0:
                ax.set_title(MODEL_LABEL[model], fontsize=10, pad=4)
            if c == 0:
                ax.set_ylabel(
                    r"$CO_2$ Emissions ($Gt\ CO_2$)" if r == 0 else "",
                    fontsize=11,
                )
                ax.text(
                    -0.42,
                    0.5,
                    scen,
                    transform=ax.transAxes,
                    rotation=90,
                    va="center",
                    ha="center",
                    fontsize=11,
                    fontweight="bold",
                )
            else:
                ax.tick_params(axis="y", labelleft=False)

    handles = [
        Patch(facecolor=color, edgecolor="none", label=name)
        for name, _, color in SECTORS
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=4,
        frameon=False,
        fontsize=11,
        bbox_to_anchor=(0.5, -0.02),
    )
    fig.tight_layout(rect=(0.02, 0.06, 1.0, 1.0))
    for ext in ("svg", "png"):
        fig.savefig(
            OUT_FIG / f"Fig5a_sector_CO2.{ext}",
            format=ext,
            bbox_inches="tight",
            dpi=300,
        )
    plt.close(fig)
    print("Wrote Fig5a_sector_CO2")


def _agreement_pct(vals: list[float]) -> float:
    arr = np.asarray(vals, dtype=float)
    arr = arr[~np.isnan(arr)]
    if len(arr) == 0:
        return float("nan")
    return 100.0 * float(np.sum(arr > 0)) / float(len(arr))


def plot_5b() -> None:
    """Old logic: x = models; extend to three year blocks side by side."""
    df = _load()
    n_models = len(MODELS_B)
    gap = 2.0  # space between year blocks
    block = n_models + gap

    fig, axes = plt.subplots(
        nrows=2,
        ncols=1,
        figsize=(12.5, 7.0),
        sharey=True,
    )

    for r, scen in enumerate(SCENARIOS):
        ax = axes[r]
        df_scen = df[
            (df["Scenario"] == scen)
            & (df["Variable"].isin([v for _, v, _ in CI_VARS]))
            & (df["Model"].isin(MODELS_B))
        ]

        for yi, year in enumerate(YEARS):
            x0 = yi * block
            model_positions = x0 + np.arange(n_models)

            # Mean bands across models (old barh style), one per sector
            for _name, var, color in CI_VARS:
                vals = []
                for model in MODELS_B:
                    row = df_scen[
                        (df_scen["Model"] == model) & (df_scen["Variable"] == var)
                    ]
                    if not row.empty and pd.notna(row.iloc[0][year]):
                        vals.append(float(row.iloc[0][year]))
                if not vals:
                    continue
                mean_val = float(np.mean(vals))
                ax.barh(
                    y=mean_val,
                    width=n_models,
                    left=x0 - 0.5,
                    height=2,
                    color=color,
                    alpha=0.3,
                    align="center",
                    zorder=0,
                )
                ag = _agreement_pct(vals)
                ag_txt = (
                    f"Ag. {ag:.0f}%"
                    if abs(ag - round(ag)) < 1e-6
                    else f"Ag. {ag:.1f}%"
                )
                # Ag labels at lower-right of each year block, above y=0
                sector_rank = [v for _, v, _ in CI_VARS].index(var)
                ax.text(
                    x0 + n_models + 0.05,
                    38 - sector_rank * 9,
                    ag_txt,
                    color=color,
                    fontsize=8,
                    ha="left",
                    va="center",
                    clip_on=False,
                )

            # Scatter: same x = model; colors = sectors; marker = model
            # Values outside axis [-25, 120] are drawn at the edge with ▲/▼
            y_lo, y_hi = -25.0, 120.0
            for j, model in enumerate(MODELS_B):
                for _name, var, color in CI_VARS:
                    row = df_scen[
                        (df_scen["Model"] == model) & (df_scen["Variable"] == var)
                    ]
                    if row.empty or pd.isna(row.iloc[0][year]):
                        continue
                    y_true = float(row.iloc[0][year])
                    if y_true > y_hi:
                        y_plot, marker, size = y_hi, "^", 160
                    elif y_true < y_lo:
                        y_plot, marker, size = y_lo, "v", 160
                    else:
                        y_plot = y_true
                        marker = MARKERS_B[j]
                        size = 110 if MARKERS_B[j] != "*" else 150
                    ax.scatter(
                        model_positions[j],
                        y_plot,
                        marker=marker,
                        color=color,
                        s=size,
                        edgecolor="black" if marker in ("^", "v") else color,
                        linewidths=1.0 if marker in ("^", "v") else 0.8,
                        zorder=2,
                    )

            mid = (model_positions[0] + model_positions[-1]) / 2.0
            ax.text(mid, -30, str(year), ha="center", va="top", fontsize=14)

        ax.axhline(0, color="black", linewidth=1)
        ax.set_ylim(-25, 120)
        ax.set_xlim(-1.2, len(YEARS) * block - gap + 1.8)
        ax.set_xticks([])
        ax.set_xticklabels([])
        ax.set_ylabel("CI decrease (% from 2020)", fontsize=14)
        ax.tick_params(axis="y", labelsize=13)
        ax.text(
            -0.06,
            0.5,
            scen,
            transform=ax.transAxes,
            rotation=90,
            va="center",
            ha="center",
            fontsize=12,
            fontweight="bold",
        )
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)

    # Legends
    sector_handles = [
        Patch(facecolor=color, edgecolor="none", label=name) for name, _, color in CI_VARS
    ]
    model_handles = [
        Line2D(
            [0],
            [0],
            marker=MARKERS_B[j],
            color="grey",
            linestyle="None",
            markersize=8 if MARKERS_B[j] != "*" else 11,
            label=MODEL_LABEL[m],
        )
        for j, m in enumerate(MODELS_B)
    ]
    oob_handles = [
        Line2D(
            [0],
            [0],
            marker="^",
            color="grey",
            linestyle="None",
            markersize=9,
            markeredgecolor="black",
            label="Above axis (>120)",
        ),
        Line2D(
            [0],
            [0],
            marker="v",
            color="grey",
            linestyle="None",
            markersize=9,
            markeredgecolor="black",
            label="Below axis (<-25)",
        ),
    ]
    leg1 = fig.legend(
        handles=sector_handles,
        loc="lower center",
        ncol=4,
        frameon=False,
        fontsize=10,
        bbox_to_anchor=(0.5, 0.08),
        title="Sector",
        title_fontsize=10,
    )
    fig.add_artist(leg1)
    leg2 = fig.legend(
        handles=model_handles,
        loc="lower center",
        ncol=4,
        frameon=False,
        fontsize=9,
        bbox_to_anchor=(0.5, 0.02),
        title="Model",
        title_fontsize=10,
    )
    fig.add_artist(leg2)
    fig.legend(
        handles=oob_handles,
        loc="lower center",
        ncol=2,
        frameon=False,
        fontsize=9,
        bbox_to_anchor=(0.5, -0.04),
        title="Out of axis (Fig.5b)",
        title_fontsize=10,
    )

    fig.tight_layout(rect=(0.03, 0.14, 0.98, 1.0))
    for ext in ("svg", "png"):
        fig.savefig(
            OUT_FIG / f"Fig5b_sector_intensity.{ext}",
            format=ext,
            bbox_inches="tight",
            dpi=300,
        )
    plt.close(fig)
    print("Wrote Fig5b_sector_intensity")


def main() -> None:
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    apply_style()
    plot_5a()
    plot_5b()


if __name__ == "__main__":
    main()
