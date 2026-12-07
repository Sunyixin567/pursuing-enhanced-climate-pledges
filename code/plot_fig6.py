# Fig.6
from __future__ import annotations

from paths import INPUT_DATA, OUT_CALC, OUT_FIG
from style import apply_style

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Wedge, Circle
from matplotlib.ticker import FuncFormatter
from matplotlib.lines import Line2D
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.ticker import FuncFormatter, MultipleLocator, MaxNLocator
from matplotlib.legend_handler import HandlerBase

# Fig.6a
# Data: outputs/calc/Fig6a.xlsx; input_data.xlsx / FeasibilityZones
def _load_6a():
    scenarios = pd.read_excel(OUT_CALC / "Fig6a.xlsx")
    feasibility = pd.read_excel(INPUT_DATA, sheet_name="FeasibilityZones")
    return scenarios, feasibility


def plot_6a():
    scenarios, feasibility = _load_6a()

    # Column aliases if coming from calc output / journal table
    xcol = "X_demand_2060" if "X_demand_2060" in scenarios.columns else "X_demand"
    ycol = "Y_supply_2060" if "Y_supply_2060" in scenarios.columns else "Y_supply"

    fig, ax = plt.subplots(figsize=(10, 8))

    zone_colors = {"A": "#c6dbef", "B": "#fff7bc", "C": "#fcae91", "D": "#d9d9d9"}
    for _, row in feasibility.iterrows():
        ax.add_patch(
            patches.Rectangle(
                (row["Xmin"], row["Ymin"]),
                row["Xmax"] - row["Xmin"],
                row["Ymax"] - row["Ymin"],
                facecolor=zone_colors.get(row["Zone"], "#eeeeee"),
                edgecolor="none",
                alpha=0.6,
            )
        )

    size_scale = 0.12
    scenario_colors = {
        "NDC": "#7A69D3",
        "NDC-ADVANCED": "#E9A083",
        "LT-LEDS": "#888888",
        "NET-ZERO": "#1FA49E",
    }

    for _, row in scenarios.iterrows():
        x, y = row[xcol], row[ycol]
        demand = row["demand"]
        fossil_share = row["Fossil_share"]
        if fossil_share > 1:
            fossil_share /= 100.0
        fossil_share = max(0.0, min(1.0, float(fossil_share)))
        radius = np.sqrt(demand * size_scale / np.pi) / 100.0

        ax.add_patch(
            Wedge((x, y), radius, 0, fossil_share * 360, facecolor="#FEA94C", edgecolor="white", linewidth=0.5)
        )
        ax.add_patch(
            Wedge((x, y), radius, fossil_share * 360, 360, facecolor="#6CC0B6", edgecolor="white", linewidth=0.5)
        )
        ax.add_patch(
            Circle((x, y), radius, facecolor="none", edgecolor=scenario_colors.get(row["Scenario"], "black"), linewidth=2)
        )

    ax.set_xlim(-0.02, 0.42)
    ax.set_ylim(-0.315, 0.12)
    ax.hlines(0, *ax.get_xlim(), colors="gray", linestyles="--")
    ax.vlines(0, *ax.get_ylim(), colors="gray", linestyles="--")
    for spine in ax.spines.values():
        spine.set_edgecolor("black")
        spine.set_linewidth(1.2)

    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v*100:.0f}%"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v*100:.0f}%"))
    ax.tick_params(labelsize=14)
    ax.set_xlabel("Ten-year change in electricity demand (% of total electricity supply)", fontsize=16)
    ax.set_ylabel("Ten-year change in fossil fuel (% of total electricity supply)", fontsize=16)
    ax.set_aspect("equal", adjustable="box")

    out_svg = OUT_FIG / "Fig6a_electricity_feasibility.svg"
    out_png = OUT_FIG / "Fig6a_electricity_feasibility.png"
    fig.savefig(out_svg, format="svg", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(out_png, format="png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", out_svg)
    print("Saved:", out_png)


# Fig.6b — share exceeding 15% feasible emission-growth range
# Data: outputs/calc/Fig6b.xlsx (3-decade mean of CO2 reduction rates)
def _load_6b() -> pd.DataFrame:
    df = pd.read_excel(OUT_CALC / "Fig6b.xlsx")
    df = df[~df["Model"].astype(str).isin({"MODEL_AVERAGE"})].copy()
    if "Exceed15_pct" not in df.columns:
        if "MeanReduction_pct" in df.columns:
            df["Exceed15_pct"] = df["MeanReduction_pct"] - 15.0
        elif {"ReductionRate_pct", "Interval"}.issubset(df.columns):
            # legacy long table: average the three decades first
            df = (
                df[df["Interval"].isin(["2020-2030", "2030-2040", "2040-2050"])]
                .groupby(["Model", "Scenario"], as_index=False)["ReductionRate_pct"]
                .mean()
                .rename(columns={"ReductionRate_pct": "MeanReduction_pct"})
            )
            df["Exceed15_pct"] = df["MeanReduction_pct"] - 15.0
        else:
            raise ValueError("Fig6b.xlsx missing Exceed15_pct / MeanReduction_pct")
    return df


def plot_6b():
    df = _load_6b()

    scenario_order = ["NDC", "NDC-ADVANCED", "LT-LEDS", "NET-ZERO"]
    scenario_labels = {
        "NDC": "NDC",
        "NDC-ADVANCED": "NDC-ADV",
        "LT-LEDS": "LT-LEDS",
        "NET-ZERO": "NET-ZERO",
    }
    scenario_fills = {
        "NDC": "#C9BDEE",
        "NDC-ADVANCED": "#F5D4C7",
        "LT-LEDS": "#B9BFCB",
        "NET-ZERO": "#A8DCD6",
    }
    model_order = [
        "CGEM-CESM",
        "E3METL-R",
        "GCAM-China-v6",
        "REMIND-China",
        "MESSAGEix-China",
        "GCAM-CHN",
        "IMED|TEC",
    ]
    model_labels = {
        "CGEM-CESM": "CGEM-CESM",
        "E3METL-R": "E3METL-R",
        "GCAM-China-v6": "GCAM-China",
        "REMIND-China": "REMIND-China",
        "MESSAGEix-China": "MESSAGEix-China",
        "GCAM-CHN": "GCAM-CHN",
        "IMED|TEC": "IMED|TEC",
    }
    model_colors = {
        "CGEM-CESM": "#E69F00",
        "E3METL-R": "#56B4E9",
        "GCAM-China-v6": "#009E73",
        "REMIND-China": "#D55E00",
        "MESSAGEix-China": "#0072B2",
        "GCAM-CHN": "#CC79A7",
        "IMED|TEC": "#F0E442",
    }

    scenarios = [s for s in scenario_order if s in set(df["Scenario"])]
    models_present = [m for m in model_order if m in set(df["Model"])]

    fig, ax = plt.subplots(figsize=(7.5, 4.5), facecolor="white")
    positions = np.arange(len(scenarios))
    box_data, box_pos = [], []
    for i, scen in enumerate(scenarios):
        vals = df.loc[df["Scenario"] == scen, "Exceed15_pct"].dropna().to_numpy(dtype=float)
        if len(vals) == 0:
            continue
        box_data.append(vals)
        box_pos.append(i)

    bp = ax.boxplot(
        box_data,
        positions=box_pos,
        vert=False,
        widths=0.45,
        patch_artist=True,
        showfliers=False,
        whis=(0, 100),
        medianprops=dict(color="black", linewidth=1.6),
        whiskerprops=dict(color="black", linewidth=1.0),
        capprops=dict(color="black", linewidth=1.0),
        boxprops=dict(edgecolor="#555555", linewidth=1.0, alpha=0.9),
    )
    for patch, scen in zip(bp["boxes"], [scenarios[i] for i in box_pos]):
        patch.set_facecolor(scenario_fills[scen])
        patch.set_alpha(0.9)

    for i, scen in enumerate(scenarios):
        sub = df[df["Scenario"] == scen]
        for _, row in sub.iterrows():
            model = row["Model"]
            color = model_colors.get(model, "#666666")
            ax.scatter(
                row["Exceed15_pct"],
                i,  # align with box center line (no vertical jitter)
                s=55,
                facecolors="none",
                edgecolors=color,
                linewidths=1.6,
                zorder=5,
            )

    ax.set_yticks(positions)
    ax.set_yticklabels([scenario_labels.get(s, s) for s in scenarios], fontsize=12)
    for tick, scen in zip(ax.get_yticklabels(), scenarios):
        tick.set_color(
            {
                "NDC": "#7868D0",
                "NDC-ADVANCED": "#E89C80",
                "LT-LEDS": "#7F8DA3",
                "NET-ZERO": "#1CA49C",
            }.get(scen, "#333333")
        )
        tick.set_fontweight("bold")
    ax.invert_yaxis()

    # Intentional: Fig.6b shows exceedance over the 15% feasible range only (x >= 0).
    x_max = max(42.0, float(np.nanmax(df["Exceed15_pct"])) * 1.05)
    ax.set_xlim(0, x_max)
    ax.xaxis.set_major_locator(MultipleLocator(14))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.tick_params(axis="x", labelsize=14)
    ax.tick_params(axis="y", length=0, labelsize=12)
    ax.set_xlabel("Share exceeding the feasible emission-growth range (%)", fontsize=12)

    for spine in ax.spines.values():
        spine.set_color("black")
        spine.set_linewidth(1.0)

    handles = [
        mpatches.Patch(
            facecolor=model_colors[m], edgecolor="none", label=model_labels[m]
        )
        for m in models_present
    ]
    ax.legend(
        handles=handles,
        loc="center left",
        bbox_to_anchor=(1.02, 0.5),
        frameon=False,
        fontsize=12,
        handlelength=1.0,
        handleheight=1.0,
        labelspacing=0.45,
        borderaxespad=0,
    )

    fig.tight_layout()
    out_png = OUT_FIG / "Fig6b_decadal_emissions.png"
    out_svg = OUT_FIG / "Fig6b_decadal_emissions.svg"
    fig.savefig(out_png, dpi=350, bbox_inches="tight", facecolor="white")
    fig.savefig(out_svg, dpi=350, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", out_png)
    print("Saved:", out_svg)


# Fig.6c
# Data: input_data.xlsx / FeasibilityTec
# (calc_fig6.py writes the full model×scenario×tech table to outputs/calc;
#  the manuscript panel uses the curated FeasibilityTec points.)
def _load_6c() -> pd.DataFrame:
    df = pd.read_excel(INPUT_DATA, sheet_name="FeasibilityTec")
    if 'Technology' in df.columns:
        df['tech'] = df['Technology'].astype(str).str.split('|').str[-1]
    if 'inf_pct' not in df.columns:
        df['inf_pct'] = df['infeasibility'] * 100.0
    return df


class ScenarioMedianHandler(HandlerBase):
    def __init__(self, fill_color, line_color, **kwargs):
        super().__init__(**kwargs)
        self.fill_color = fill_color
        self.line_color = line_color

    def create_artists(self, legend, orig_handle, xdescent, ydescent, width, height, fontsize, trans):
        side = min(width, height)
        x0 = xdescent + (width - side) * 0.5
        y0 = ydescent + (height - side) * 0.5
        rect = mpatches.Rectangle((x0, y0), side, side, facecolor=self.fill_color, edgecolor="none", transform=trans)
        ymid = y0 + side / 2
        line = Line2D(
            [x0 + 0.12 * side, x0 + 0.88 * side],
            [ymid, ymid],
            color=self.line_color,
            linewidth=2.0,
            transform=trans,
        )
        return [rect, line]


def plot_6c():
    df = _load_6c()

    tech_order = ["Coal", "Biomass", "Nuclear", "Solar", "Wind"]
    scenario_colors = {
        "NDC": "#7868D0",
        "NDC-ADVANCED": "#E89C80",
        "LT-LEDS": "#888888",
        "NET-ZERO": "#1CA49C",
    }
    scenario_order = ["NDC", "NDC-ADVANCED", "LT-LEDS", "NET-ZERO"]

    gap = 0.5
    rows = []
    y = 0.0
    for tech in tech_order:
        sub = (
            df[df["tech"] == tech]
            .sort_values(["inf_pct", "Model", "Scenario"], ascending=True)
            .reset_index(drop=True)
        )
        if sub.empty:
            continue
        for _, row in sub.iterrows():
            r = row.to_dict()
            r["y"] = y
            rows.append(r)
            y += 1.0
        y += gap

    plot_df = pd.DataFrame(rows)
    inf_cmap = LinearSegmentedColormap.from_list("infeasibility", ["#C41E3A", "#FFFFFF", "#2166AC"])
    vmax = float(np.max(np.abs(plot_df["inf_pct"])))
    norm = Normalize(vmin=-vmax, vmax=vmax)

    fig = plt.figure(figsize=(7, 9.5), facecolor="white")
    ax = fig.add_axes([0.16, 0.06, 0.76, 0.78])

    for _, row in plot_df.iterrows():
        x = row["inf_pct"]
        ax.hlines(y=row["y"], xmin=0, xmax=x, colors=scenario_colors.get(row["Scenario"], "#333333"), linewidth=1.5, zorder=2, alpha=0.9)
        ax.scatter(x, row["y"], c="#D0D0D0", s=140, zorder=3, edgecolors="none", alpha=0.55)
        ax.scatter(x, row["y"], c=[inf_cmap(norm(x))], s=80, zorder=4, edgecolors="none", alpha=0.9)

    ax.axvline(0, color="black", linewidth=1.2, zorder=1)
    ax.set_yticks(plot_df["y"])
    ax.set_yticklabels(plot_df["Model"], fontsize=10)
    ax.invert_yaxis()
    ax.set_xlim(-4, 6)
    ax.xaxis.set_major_locator(MultipleLocator(2))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.set_xlabel("Share exceeding the technical inertia feasibility threshold (%)", fontsize=11)

    proxy_handles = [mpatches.Patch(label=s) for s in scenario_order]
    handler_map = {
        proxy_handles[i]: ScenarioMedianHandler(fill_color=scenario_colors[s], line_color=scenario_colors[s])
        for i, s in enumerate(scenario_order)
    }
    leg = ax.legend(
        handles=proxy_handles,
        labels=scenario_order,
        handler_map=handler_map,
        title="Scenario",
        loc="upper right",
        bbox_to_anchor=(0.98, 0.98),
        frameon=False,
        fontsize=9,
        title_fontsize=10,
    )

    fig.canvas.draw()
    leg_bbox = leg.get_window_extent(fig.canvas.get_renderer()).transformed(ax.transAxes.inverted())
    cbar_height = 0.028
    cbar_bottom = leg_bbox.y0 - 0.07
    ax.text(leg_bbox.x0, leg_bbox.y0 - 0.02, "Infeasibility", transform=ax.transAxes, ha="left", va="top", fontsize=10)
    n_seg = 256
    seg_w = leg_bbox.width / n_seg
    for i in range(n_seg):
        t = i / (n_seg - 1)
        val = -vmax + 2 * vmax * t
        ax.add_patch(
            mpatches.Rectangle(
                (leg_bbox.x0 + i * seg_w, cbar_bottom),
                seg_w + 1e-4,
                cbar_height,
                transform=ax.transAxes,
                facecolor=inf_cmap(norm(val)),
                edgecolor="none",
                clip_on=False,
                zorder=10,
            )
        )

    out_svg = OUT_FIG / "Fig6c_tech_inertia.svg"
    out_png = OUT_FIG / "Fig6c_tech_inertia.png"
    fig.savefig(out_svg, format="svg", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(out_png, format="png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", out_svg)
    print("Saved:", out_png)


def main() -> None:
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    apply_style()
    plot_6a()
    plot_6b()
    plot_6c()


if __name__ == "__main__":
    main()
