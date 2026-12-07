# Fig.4 — sector contribution waterfalls (model-mean scenario transitions)
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from paths import INPUT_DATA, OUT_FIG
from style import apply_style

SECTORS = [
    ("Electricity", "Emissions|CO2|Energy|Supply|Electricity"),
    ("Industry", "Emissions|CO2|Energy|Demand|Industry"),
    ("Transport", "Emissions|CO2|Energy|Demand|Transportation"),
    ("Building", "Emissions|CO2|Energy|Demand|Residential and Commercial"),
]
TOTAL_VAR = "Emissions|CO2"

# Six main-text panels: Fig4a/b/c x 2035/2060
PANELS = [
    {
        "sheet": "SectorCO2_NDC_ADV",
        "policy": "NDC",
        "final": "NDC-ADVANCED",
        "year": 2035,
        "out": "Fig4a_NDC_to_ADVANCED_2035",
        "models": None,  # all models in sheet
    },
    {
        "sheet": "SectorCO2_NDC_ADV",
        "policy": "NDC",
        "final": "NDC-ADVANCED",
        "year": 2060,
        "out": "Fig4a_NDC_to_ADVANCED_2060",
        "models": None,
    },
    {
        "sheet": "SectorCO2_ADV_LTLEDS",
        "policy": "NDC-ADVANCED",
        "final": "LT-LEDS",
        "year": 2035,
        "out": "Fig4b_ADVANCED_to_LTLEDS_2035",
        "models": None,
    },
    {
        "sheet": "SectorCO2_ADV_LTLEDS",
        "policy": "NDC-ADVANCED",
        "final": "LT-LEDS",
        "year": 2060,
        "out": "Fig4b_ADVANCED_to_LTLEDS_2060",
        "models": None,
    },
    {
        "sheet": "SectorCO2_ADV_NETZERO",
        "policy": "NDC-ADVANCED",
        "final": "NET-ZERO",
        "year": 2035,
        "out": "Fig4c_ADVANCED_to_NETZERO_2035",
        # Match manuscript: same 6-model set as Fig4a/b (exclude MESSAGEix-China)
        "models": [
            "CGEM-CESM",
            "E3METL-R",
            "GCAM-China",
            "GCAM-CHN",
            "IMED|TEC",
            "REMIND-China",
        ],
    },
    {
        "sheet": "SectorCO2_ADV_NETZERO",
        "policy": "NDC-ADVANCED",
        "final": "NET-ZERO",
        "year": 2060,
        "out": "Fig4c_ADVANCED_to_NETZERO_2060",
        "models": [
            "CGEM-CESM",
            "E3METL-R",
            "GCAM-China",
            "GCAM-CHN",
            "IMED|TEC",
            "REMIND-China",
        ],
    },
]

FINAL_COLOR = "#E9A083"
POLICY_COLOR = "#9580BC"
SECTOR_COLORS = ["#F2C94C", "#C55A11", "#4C9ED9", "#548235"]


def _mean_mt100(df: pd.DataFrame, scenario: str, variable: str, year: int) -> float:
    s = df[(df["Scenario"] == scenario) & (df["Variable"] == variable)][year].dropna()
    return float(s.mean()) / 100.0


def panel_values(cfg: dict) -> dict:
    df = pd.read_excel(INPUT_DATA, sheet_name=cfg["sheet"])
    if cfg["models"] is not None:
        df = df[df["Model"].isin(cfg["models"])]
    year = cfg["year"]
    policy = _mean_mt100(df, cfg["policy"], TOTAL_VAR, year)
    final = _mean_mt100(df, cfg["final"], TOTAL_VAR, year)
    reductions = []
    for _name, var in SECTORS:
        vp = _mean_mt100(df, cfg["policy"], var, year)
        vf = _mean_mt100(df, cfg["final"], var, year)
        reductions.append(vp - vf)
    reductions = np.asarray(reductions, dtype=float)
    remaining = policy - float(reductions.sum())
    return {
        "policy": policy,
        "final": final,
        "remaining": remaining,
        "reductions": reductions,
        "policy_label": cfg["policy"],
        "final_label": cfg["final"],
    }


def draw_waterfall(ax, vals: dict) -> None:
    policy = vals["policy"]
    final = vals["final"]
    remaining = vals["remaining"]
    reductions = vals["reductions"]
    sector_names = [n for n, _ in SECTORS]

    sector_left = remaining + np.cumsum(np.insert(reductions[:-1], 0, 0))
    y_policy, y_final = 5, 4
    y_sectors = np.array([3, 2, 1, 0])

    ax.barh(y_final, final, left=0, height=0.55, color=FINAL_COLOR)
    ax.barh(y_policy, policy, left=0, height=0.55, color=POLICY_COLOR)
    ax.barh(
        y_sectors,
        reductions,
        left=sector_left,
        height=0.45,
        color=SECTOR_COLORS,
    )

    # Font / size from 部门减排贡献.ipynb (aggregate Fig.4 source).
    ax.axvline(x=remaining, color="grey", linestyle="--", linewidth=0.9, zorder=3)
    ax.text(
        remaining,
        1.02,
        f"{remaining:.2f}",
        transform=ax.get_xaxis_transform(),
        ha="left",
        va="bottom",
        fontsize=10,
        color="grey",
        clip_on=False,
    )
    ax.text(final + 0.4, y_final, f"{final:.2f}", va="center", fontsize=10)
    ax.text(
        policy + 0.8,
        y_policy,
        f"{policy:.2f}",
        va="center",
        fontsize=10,
        fontweight="bold",
    )
    for y, left, red in zip(y_sectors, sector_left, reductions):
        ax.text(left + red + 0.4, y, f"{red:.2f}", va="center", fontsize=10)

    ax.set_yticks([y_policy, y_final] + list(y_sectors))
    ax.set_yticklabels(
        [vals["policy_label"], vals["final_label"]] + sector_names, fontsize=12
    )
    ax.set_xlim(0, 120)
    ax.set_xlabel("Unit: Hundred Million CO2", fontsize=13)
    ax.tick_params(axis="x", labelsize=13)
    ax.tick_params(axis="y", labelsize=13)
    ax.xaxis.grid(True, linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)


def plot_panel(cfg: dict) -> None:
    vals = panel_values(cfg)
    fig, ax = plt.subplots(figsize=(5.5, 4))
    draw_waterfall(ax, vals)
    fig.tight_layout()
    for ext in ("svg", "png"):
        fig.savefig(OUT_FIG / f"{cfg['out']}.{ext}", format=ext, bbox_inches="tight")
    plt.close(fig)
    print("Wrote", cfg["out"])


def main() -> None:
    apply_style()
    for cfg in PANELS:
        plot_panel(cfg)


if __name__ == "__main__":
    main()
