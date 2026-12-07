# Fig.6 calculations from input_data.xlsx
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from paths import INPUT_DATA, OUT_CALC

CORE_MODELS = [
    "E3METL-R",
    "REMIND-China",
    "MESSAGEix-China",
    "GCAM-China-v6",
    "IMED|TEC",
    "CGEM-CESM",
    "GCAM-CHN",
]

FOSSIL_VARS = [
    "Secondary Energy|Electricity|Coal",
    "Secondary Energy|Electricity|Gas",
    "Secondary Energy|Electricity|Oil",
]
ELEC_VAR = "Secondary Energy|Electricity"
ELEC_SUB_VARS = [
    "Secondary Energy|Electricity|Biomass",
    "Secondary Energy|Electricity|Coal",
    "Secondary Energy|Electricity|Gas",
    "Secondary Energy|Electricity|Hydro",
    "Secondary Energy|Electricity|Nuclear",
    "Secondary Energy|Electricity|Oil",
    "Secondary Energy|Electricity|Solar",
    "Secondary Energy|Electricity|Wind",
]
FOCUS_TECHS = [
    "Secondary Energy|Electricity|Coal",
    "Secondary Energy|Electricity|Biomass",
    "Secondary Energy|Electricity|Nuclear",
    "Secondary Energy|Electricity|Solar",
    "Secondary Energy|Electricity|Wind",
]
INTERVALS_4 = [(2020, 2030), (2030, 2040), (2040, 2050), (2050, 2060)]


def _year_cols(df: pd.DataFrame) -> list:
    return [c for c in df.columns if isinstance(c, (int, float, np.integer))]


def _load_electricity(path: Path | None = None) -> pd.DataFrame:
    return pd.read_excel(path or INPUT_DATA, sheet_name="ElectricityGeneration")


def _ensure_total_electricity(df: pd.DataFrame) -> pd.DataFrame:
    years = _year_cols(df)
    rows = []
    for (model, scenario), g in df.groupby(["Model", "Scenario"]):
        if (g["Variable"] == ELEC_VAR).any():
            continue
        sub = g[g["Variable"].isin(ELEC_SUB_VARS)]
        if sub.empty:
            continue
        summed = sub[years].sum(axis=0)
        new_row = {"Model": model, "Scenario": scenario, "Variable": ELEC_VAR}
        for y in years:
            new_row[y] = summed[y]
        rows.append(new_row)
    if rows:
        df = pd.concat([df, pd.DataFrame(rows)], ignore_index=True)
    return df


# Fig.6a — electricity demand vs fossil change
def calc_6a() -> None:
    df = _ensure_total_electricity(_load_electricity())
    years = _year_cols(df)
    rows = []
    for (model, scenario), g in df.groupby(["Model", "Scenario"]):
        elec_row = g[g["Variable"] == ELEC_VAR]
        if elec_row.empty:
            elec_series = g[g["Variable"].isin(ELEC_SUB_VARS)][years].sum(axis=0)
        else:
            elec_series = elec_row.iloc[0][years]
        fossil_series = g[g["Variable"].isin(FOSSIL_VARS)][years].sum(axis=0)
        for start, end in INTERVALS_4:
            T0, T1 = float(elec_series[start]), float(elec_series[end])
            S0, S1 = float(fossil_series[start]), float(fossil_series[end])
            denom = (T0 + T1) / 2.0
            if denom == 0:
                d_i = t_i = np.nan
            else:
                d_i = (S1 - S0) / denom
                t_i = (T1 - T0) / denom
            rows.append(
                {
                    "Model": model,
                    "Scenario": str(scenario).replace("NDC_ADVANCED", "NDC-ADVANCED"),
                    "Interval": f"{start}-{end}",
                    "D_i": d_i,
                    "T_i": t_i,
                }
            )
    intervals = pd.DataFrame(rows)
    means = (
        intervals.groupby(["Model", "Scenario"], as_index=False)[["D_i", "T_i"]]
        .mean()
        .rename(columns={"D_i": "Y_supply_2060", "T_i": "X_demand_2060"})
    )

    year = 2060
    extra = []
    for (model, scenario), g in df.groupby(["Model", "Scenario"]):
        elec = g[g["Variable"] == ELEC_VAR]
        if elec.empty or year not in elec.columns:
            continue
        total = float(elec[year].iloc[0])
        fossil = float(g[g["Variable"].isin(FOSSIL_VARS)][year].sum())
        extra.append(
            {
                "Model": model,
                "Scenario": str(scenario).replace("NDC_ADVANCED", "NDC-ADVANCED"),
                "demand": total,
                "Fossil_share": (fossil / total) if total else np.nan,
            }
        )
    means = means.merge(pd.DataFrame(extra), on=["Model", "Scenario"], how="left")

    intervals.to_excel(OUT_CALC / "electricity_feasibility_intervals.xlsx", index=False)
    means.to_excel(OUT_CALC / "electricity_feasibility_means.xlsx", index=False)
    means.to_excel(OUT_CALC / "Fig6a.xlsx", index=False)
    print("Saved Fig6a:", len(means), "rows")


# Fig.6b — decadal CO2 reduction vs 15%
def calc_6b() -> None:
    df = pd.read_excel(INPUT_DATA, sheet_name="CO2_emissions")
    obj_cols = [c for c in df.columns if df[c].dtype == object]
    var_col = next(c for c in obj_cols if (df[c].astype(str) == "Emissions|CO2").any())
    scen_tokens = {"NDC", "NDC-ADVANCED", "LT-LEDS", "NET-ZERO", "NDC_ADVANCED"}
    model_tokens = set(CORE_MODELS)
    scen_col = max(obj_cols, key=lambda c: len(set(df[c].dropna().astype(str)) & scen_tokens))
    model_col = max(obj_cols, key=lambda c: len(set(df[c].dropna().astype(str)) & model_tokens))

    years = [2020, 2030, 2040, 2050]
    d = df[df[var_col].astype(str) == "Emissions|CO2"][[model_col, scen_col] + years].copy()
    d = d.groupby([model_col, scen_col], as_index=False).mean(numeric_only=True)
    d = d.rename(columns={model_col: "Model", scen_col: "Scenario"})
    d["Scenario"] = d["Scenario"].astype(str).replace({"NDC_ADVANCED": "NDC-ADVANCED"})
    d["rr_2020_2030"] = (d[2020] - d[2030]) / d[2020]
    d["rr_2030_2040"] = (d[2030] - d[2040]) / d[2030]
    d["rr_2040_2050"] = (d[2040] - d[2050]) / d[2040]
    for col in ["rr_2020_2030", "rr_2030_2040", "rr_2040_2050"]:
        d[f"{col}_pct"] = d[col] * 100.0

    long = d.melt(
        id_vars=["Model", "Scenario"],
        value_vars=["rr_2020_2030_pct", "rr_2030_2040_pct", "rr_2040_2050_pct"],
        var_name="Interval",
        value_name="ReductionRate_pct",
    )
    long["Interval"] = long["Interval"].map(
        {
            "rr_2020_2030_pct": "2020-2030",
            "rr_2030_2040_pct": "2030-2040",
            "rr_2040_2050_pct": "2040-2050",
        }
    )
    long = long[long["Model"].isin(CORE_MODELS)].copy()
    long["Relative_pp_to_15"] = long["ReductionRate_pct"] - 15.0

    # Panel metric: arithmetic mean of the three decade rates, then share above 15%
    d = d[d["Model"].isin(CORE_MODELS)].copy()
    d["MeanReduction_pct"] = d[
        ["rr_2020_2030_pct", "rr_2030_2040_pct", "rr_2040_2050_pct"]
    ].mean(axis=1)
    d["Exceed15_pct"] = d["MeanReduction_pct"] - 15.0
    panel = d[["Model", "Scenario", "MeanReduction_pct", "Exceed15_pct"]].copy()

    d.to_excel(OUT_CALC / "emissions_reduction_rate_3decades_wide.xlsx", index=False)
    long.to_excel(OUT_CALC / "emissions_reduction_rate_3decades_long.xlsx", index=False)
    panel.to_excel(OUT_CALC / "Fig6b.xlsx", index=False)
    print("Saved Fig6b:", len(panel), "rows (3-decade mean)")


# Fig.6c — technology inertia
def calc_6c() -> None:
    df = _ensure_total_electricity(_load_electricity())
    rows = []
    for (model, scenario), g in df.groupby(["Model", "Scenario"]):
        total = g[g["Variable"] == ELEC_VAR]
        if total.empty:
            continue
        for start, end in INTERVALS_4:
            t0 = float(total[start].values[0])
            t1 = float(total[end].values[0])
            denom = (t0 + t1) / 2.0
            for tech in FOCUS_TECHS:
                tech_row = g[g["Variable"] == tech]
                if tech_row.empty or denom == 0:
                    continue
                s0 = float(tech_row[start].values[0])
                s1 = float(tech_row[end].values[0])
                rows.append(
                    {
                        "Model": model,
                        "Scenario": str(scenario).replace("NDC_ADVANCED", "NDC-ADVANCED"),
                        "Technology": tech,
                        "Interval": f"{start}-{end}",
                        "D_i": (s1 - s0) / denom,
                    }
                )
    intervals = pd.DataFrame(rows)
    means = (
        intervals.groupby(["Model", "Scenario", "Technology"], as_index=False)["D_i"]
        .mean()
        .rename(columns={"D_i": "D_i_mean"})
    )
    thr = pd.read_excel(INPUT_DATA, sheet_name="TechThresholds")
    result = means.merge(
        thr[["Technology", "threshold", "signed_threshold"]], on="Technology", how="left"
    )
    result["infeasibility"] = result["D_i_mean"] - result["signed_threshold"]
    result["inf_pct"] = result["infeasibility"] * 100.0

    intervals.to_excel(OUT_CALC / "tech_feasibility_intervals.xlsx", index=False)
    result.to_excel(OUT_CALC / "tech_feasibility_means.xlsx", index=False)
    result.to_excel(OUT_CALC / "Fig6c_calculated.xlsx", index=False)
    print("Saved Fig6c:", len(result), "rows")


def main() -> None:
    OUT_CALC.mkdir(parents=True, exist_ok=True)
    calc_6a()
    calc_6b()
    calc_6c()


if __name__ == "__main__":
    main()
