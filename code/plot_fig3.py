# Fig.3
from __future__ import annotations

from paths import INPUT_DATA, OUT_CALC, OUT_FIG
from style import apply_style


# Fig.3a
# Data: input_data.xlsx / Summary_2050
def plot_3a() -> None:
    import numpy as np
    import matplotlib.pyplot as plt

    # ================================

    # ================================
    models = ['E3METL-R', 'CGEM-CESM', 'GCAM-China-v6', 'GCAM-CHN',
              'IMED|TEC', 'MESSAGEix-China', 'REMIND-China']

    scenarios = ['NDC', 'NDC-ADVANCED', 'LT-LEDS', 'NET-ZERO']
    custom_colors = ['#C9BDEE', '#F5D4C7', '#B9BFCB', '#1FA49E']
    alphas = [1,1, 1, 0.7]

    # ================================

    # ================================
    # ================================

    # ================================
    import pandas as pd

    df = pd.read_excel(INPUT_DATA, sheet_name='Summary_2050')
    df.columns = [str(c).strip() for c in df.columns]


    df = df.rename(columns={
        "Model": "model",
        "Scenario": "scenario",
        "Variable": "variable",
    })

    year_col = "2050"


    var_map = {
        "Reduction of 2020": "emission",
        "Renewable share of electricity": "energy",
        "Capacity|Electricity|Solar&Wind": "ws"
    }


    n_s = len(scenarios)
    n_m = len(models)

    emission_data = np.zeros((n_s, n_m))
    energy_data   = np.zeros((n_s, n_m))
    ws_data       = np.zeros((n_s, n_m))


    for i, scen in enumerate(scenarios):
        for j, mod in enumerate(models):
            sub = df[(df["scenario"] == scen) & (df["model"] == mod)]

            for var, target in var_map.items():
                val = sub.loc[sub["variable"] == var, year_col]
                if not val.empty:
                    if target == "emission":
                        emission_data[i, j] = val.values[0]
                    elif target == "energy":
                        energy_data[i, j] = val.values[0]
                    elif target == "ws":
                        ws_data[i, j] = val.values[0]
                else:

                    pass

    ws_max = np.max(ws_data)

    # ================================

    # ================================
    n_models = len(models)
    theta_width = 2 * np.pi / n_models
    theta_start = np.linspace(0, 2 * np.pi, n_models, endpoint=False)

    fig, ax = plt.subplots(subplot_kw={'projection': 'polar'}, figsize=(11, 11))

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    # ================================

    # ================================
    r_outer = 110
    bar_thickness = 6


    for i, angle in enumerate(theta_start):
        for j in range(len(scenarios)-1, -1, -1):
            scenario = scenarios[j]


            r1 = emission_data[j][i]
            ax.bar(x=angle, height=r1, width=theta_width/2,
                   color=custom_colors[j], alpha=alphas[j],
                   align='edge', edgecolor='black', linewidth=0.5)


            r2 = energy_data[j][i]
            ax.bar(x=angle + theta_width/2, height=r2, width=theta_width/2,
                   color=custom_colors[j], alpha=alphas[j],
                   hatch='..', align='edge',
                   edgecolor='black', linewidth=0.5)


            val = ws_data[j, i]
            frac = val / ws_max
            bar_angle = theta_width * frac
            ax.bar(x=angle, height=bar_thickness, width=bar_angle,
                   bottom=r_outer,
                   color=custom_colors[j], alpha=alphas[j],
                   align='edge', edgecolor=custom_colors[j], linewidth=0.8)

    # ================================

    # ================================
    ax.set_xticks([])
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels([])
    ax.grid(True, linestyle='--')

    plt.tight_layout()
    plt.savefig(OUT_FIG / "Fig3a_polar_summary.svg", format='svg', dpi=300)
    pass  # pass  # non-interactive


# Fig.3b
# Data: input_data.xlsx / CO2_emissions
def plot_3b() -> None:
    import pandas as pd
    import matplotlib.pyplot as plt
    import matplotlib.lines as mlines
    import numpy as np


    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial'],
        'axes.unicode_minus': False,
        'axes.linewidth': 1.0
    })


    df = pd.read_excel(INPUT_DATA, sheet_name='CO2_emissions')


    scenarios = ['NDC', 'NDC-ADVANCED', 'LT-LEDS', 'NET-ZERO']
    models = [
        'E3METL-R', 'REMIND-China', 'MESSAGEix-China',
        'GCAM-China-v6', 'CGEM-CESM', 'IMED|TEC', 'GCAM-CHN'
    ]

    scenario_colors = ['#C9BDEE', '#F5D4C7', '#B9BFCB', '#1FA49E']


    # Main panel only: scenario mean trajectories + ranges (no left-side historical/inset).
    projection_years = [
        2020, 2025, 2030, 2035, 2040, 2045, 2050,
        2055, 2060, 2065, 2070, 2075, 2080, 2085, 2090, 2095, 2100
    ]

    plt.figure(figsize=(6.5, 5))

    for scenario, color in zip(scenarios, scenario_colors):

        all_model_projection_data = []

        for model in models:
            model_data = df[
                (df['Scenario'] == scenario) &
                (df['Model'] == model) &
                (df['Variable'] == 'Emissions|CO2')
            ]

            if model_data.empty:
                continue

            projection_emissions = [
                model_data[yr].values[0] / 1000.0 if yr in model_data.columns else np.nan
                for yr in projection_years
            ]

            all_model_projection_data.append(projection_emissions)

        if not all_model_projection_data:
            continue

        all_model_projection_data = np.array(all_model_projection_data)

        mean_val = np.nanmean(all_model_projection_data, axis=0)
        p0 = np.nanpercentile(all_model_projection_data, 0, axis=0)
        p100 = np.nanpercentile(all_model_projection_data, 100, axis=0)

        keep = np.array(projection_years) <= 2050
        years_to_2050 = np.array(projection_years)[keep]

        plt.fill_between(
            years_to_2050,
            p0[keep],
            p100[keep],
            color=color,
            alpha=0.15
        )

        plt.plot(
            years_to_2050,
            mean_val[keep],
            color=color,
            linewidth=2.5
        )

    plt.xlim(2020, 2050)
    plt.ylim(0, 14)
    plt.xticks([2020, 2030, 2040, 2050], fontsize=16)
    plt.yticks(fontsize=16)

    #plt.ylabel('CO$_2$ emissions (Gt)', fontsize=18)

    ax = plt.gca()
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()


    scenario_handles = [
        mlines.Line2D([], [], color=c, lw=2.5, label=s)
        for s, c in zip(scenarios, scenario_colors)
    ]
    plt.legend(
        handles=scenario_handles,
        loc='upper right',
        fontsize=10,
        frameon=False,
        title='Scenario'
    )


    plt.savefig(OUT_FIG / 'Fig3b_CO2_pathways.svg',
        format='svg',
        dpi=300,
        bbox_inches='tight'
    )
    pass  # pass  # non-interactive


# Fig.3c
# Data: input_data.xlsx / RE_capacity
def plot_3c() -> None:
    import pandas as pd
    import matplotlib.pyplot as plt
    import numpy as np


    apply_style()
    df = pd.read_excel(INPUT_DATA, sheet_name='RE_capacity')

    years = [2035, 2050, 2060]

    models = [
        'REMIND-China', 'GCAM-CHN', 'IMED|TEC', 'E3METL-R',
        'GCAM-China-v6', 'MESSAGEix-China', 'CGEM-CESM'
    ]

    model_colors = {
        'E3METL-R': '#4C72B0',
        'REMIND-China': '#5DA5DA',
        'MESSAGEix-China': '#1B9E77',
        'GCAM-China-v6': '#59A14F',
        'IMED|TEC': '#8DA0CB',
        'CGEM-CESM': '#7570B3',
        'GCAM-CHN': '#6A51A3'
    }

    markers = ['*', '^', 's', 'o', 'D', 'p', 'v']


    scenarios = ['NDC', 'NDC-ADVANCED', 'LT-LEDS', 'NET-ZERO']
    scenario_colors = {
        'NDC': '#C9BDEE',
        'NDC-ADVANCED': '#F5D4C7',
        'LT-LEDS': '#B9BFCB',
        'NET-ZERO': '#1FA49E'
    }


    fig, ax = plt.subplots(figsize=(12, 6))
    positions = [0, 1, 2, 3]
    year_gap = 1.0

    year_centers = []
    for j, year in enumerate(years):
        x0 = j * (len(positions) + year_gap)
        year_centers.append(x0 + (len(positions) - 1) / 2)

        for i, scenario in enumerate(scenarios):
            df_scenario = df[
                (df['Scenario'] == scenario) &
                (df['Model'].isin(models)) &
                (df['Variable'] == 'Capacity|Electricity|Renewables (incl. Biomass)')
            ]
            data = df_scenario[year].dropna().values

            box = ax.boxplot(
                data,
                positions=[x0 + positions[i]],
                widths=0.65,
                patch_artist=True,
                showfliers=False,
                whiskerprops=dict(color='black', linewidth=1.0),
                capprops=dict(color='none'),
                medianprops=dict(color='black', linewidth=2.0)
            )

            for patch in box['boxes']:
                patch.set_facecolor(scenario_colors[scenario])
                patch.set_edgecolor('black')
                patch.set_alpha(1.0)

    ax.set_xlim(-0.5, year_centers[-1] + (len(positions) - 1) / 2 + 0.5)
    ax.set_ylim(1000, 10000)
    ax.set_xticks([])
    ax.tick_params(axis='y', labelsize=16)

    plt.tight_layout()
    plt.savefig(OUT_FIG / 'Fig3c_RE_capacity.svg', format='svg')
    pass  # pass  # non-interactive


def main() -> None:
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    apply_style()
    plot_3a()
    plot_3b()
    plot_3c()


if __name__ == "__main__":
    main()
