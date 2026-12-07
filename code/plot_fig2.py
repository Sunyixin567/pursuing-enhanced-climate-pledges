# Fig.2
from __future__ import annotations

from paths import INPUT_DATA, OUT_CALC, OUT_FIG
from style import apply_style


# Fig.2a (CO2)
# Data: input_data.xlsx / CO2_pathway
def plot_2a_co2() -> None:
    import pandas as pd
    import matplotlib.pyplot as plt
    import numpy as np
    import matplotlib.lines as mlines


    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial'],
        'font.size': 12,
        'axes.labelsize': 14,
        'axes.titlesize': 14,
        'xtick.labelsize': 12,
        'ytick.labelsize': 12,
        'legend.fontsize': 11,
        'axes.unicode_minus': False
    })


    df = pd.read_excel(INPUT_DATA, sheet_name='CO2_pathway')


    scenarios = ['NDC-ADVANCED', 'NDC']

    models = [
        'REMIND-China', 'GCAM-CHN', 'IMED|TEC', 'E3METL-R',
        'GCAM-China-v6', 'MESSAGEix-China', 'CGEM-CESM'
    ]


    model_style = {
        'E3METL-R': {
            'color': '#4C72B0',
            'marker': '*',
            'linestyle': '-'
        },
        'REMIND-China': {
            'color': '#5DA5DA',
            'marker': '^',
            'linestyle': '-'
        },
        'MESSAGEix-China': {
            'color': '#1B9E77',
            'marker': 's',
            'linestyle': '-'
        },
        'GCAM-China-v6': {
            'color': '#59A14F',
            'marker': 'o',
            'linestyle': '--'
        },
        'IMED|TEC': {
            'color': '#8DA0CB',
            'marker': 'D',
            'linestyle': ':'
        },
        'CGEM-CESM': {
            'color': '#7570B3',
            'marker': 'p',
            'linestyle': '-.'
        },
        'GCAM-CHN': {
            'color': '#6A51A3',
            'marker': 'v',
            'linestyle': '--'
        }
    }

    custom_colors = ['#F5D4C7', '#C9BDEE']
    scenario_linestyles = {
        'NDC-ADVANCED': '-',
        'NDC': '--'
    }
    iea_color = '#8B0000'


    historical_years = [2005, 2010, 2015, 2020]
    projection_years = [2020, 2025, 2030, 2035]


    plt.figure(figsize=(5.3, 5))


    plt.gca().add_artist(
        mlines.Line2D([], [], color='black', lw=1.5, label='Historical data')
    )
    plt.gca().add_artist(
        mlines.Line2D([], [], color=iea_color, lw=2, label='IEA projection')
    )


    for scenario in scenarios:
        scenario_color = custom_colors[scenarios.index(scenario)]
        scenario_linestyle = scenario_linestyles[scenario]
        all_model_projection_data = []

        for model in models:

            model_data = df[
                (df['Scenario'] == scenario) &
                (df['Model'] == model) &
                (df['Variable'] == 'Emissions|CO2')
            ]

            if model_data.empty:
                continue

            style = model_style[model]


            hist = [model_data[y].values[0] for y in historical_years]
            plt.plot(
                historical_years, hist,
                color='black', lw=1.5, alpha=0.7
            )


            proj = [model_data[y].values[0] for y in projection_years]

            if scenario != 'NDC':
                plt.plot(
                    projection_years, proj,
                    color=style['color'],
                    linestyle=style['linestyle'],
                    marker=style['marker'],
                    markersize=6,
                    alpha=0.9,
                    zorder=6,
                    label=model
                )

            all_model_projection_data.append(proj)


            if scenario == 'NDC-ADVANCED' and 'top' in model_data.columns:
                y_2035 = model_data[2035].values[0]
                y_top = model_data['top'].values[0]

                if not np.isnan(y_2035) and not np.isnan(y_top):
                    x_line = projection_years[-1] + 0.6 + models.index(model) * 0.48

                    plt.plot(
                        [x_line, x_line],
                        [y_2035, y_top],
                        color=style['color'],
                        linestyle=style['linestyle'],
                        lw=2,
                        alpha=0.9,
                        zorder=6
                    )


        arr = np.array(all_model_projection_data)
        p0 = np.nanpercentile(arr, 0, axis=0)
        p100 = np.nanpercentile(arr, 100, axis=0)

        if scenario == 'NDC':
            plt.fill_between(
                projection_years, p0, p100,
                color=scenario_color,
                alpha=0.0,
                zorder=2,
                label='NDC range'
            )
        else:
            plt.fill_between(
                projection_years, p0, p100,
                color=scenario_color,
                alpha=0.3,
                zorder=3,
                label='NDC-ADVANCED range'
            )


    plt.xlim(2020, 2039)
    plt.xticks(np.arange(2020, 2039, 5))
    plt.ylim(6, 14.2)

    plt.xticks(fontsize=13)
    plt.yticks(fontsize=13)

    plt.gca().spines['top'].set_visible(False)
    plt.gca().spines['right'].set_visible(False)

    #plt.legend(loc='lower left', fontsize=11)
    plt.tight_layout()
    plt.savefig(OUT_FIG / 'Fig2a_CO2_pathway.svg', dpi=300, bbox_inches='tight')
    pass  # pass  # non-interactive


# Fig.2a (GHG)
# Data: input_data.xlsx / GHG_pathway
def plot_2a_ghg() -> None:
    import pandas as pd
    import matplotlib.pyplot as plt
    import numpy as np
    import matplotlib.lines as mlines


    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial'],
        'font.size': 12,
        'axes.labelsize': 14,
        'axes.titlesize': 14,
        'xtick.labelsize': 12,
        'ytick.labelsize': 12,
        'legend.fontsize': 11,
        'axes.unicode_minus': False
    })


    df = pd.read_excel(INPUT_DATA, sheet_name='GHG_pathway')


    scenarios = ['NDC-ADVANCED', 'NDC']

    models = [
        'REMIND-China', 'GCAM-CHN', 'IMED|TEC', 'E3METL-R',
        'GCAM-China-v6', 'MESSAGEix-China', 'CGEM-CESM'
    ]


    model_style = {
        'E3METL-R': {
            'color': '#4C72B0',
            'marker': '*',
            'linestyle': '-'
        },
        'REMIND-China': {
            'color': '#5DA5DA',
            'marker': '^',
            'linestyle': '-'
        },
        'MESSAGEix-China': {
            'color': '#1B9E77',
            'marker': 's',
            'linestyle': '-'
        },
        'GCAM-China-v6': {
            'color': '#59A14F',
            'marker': 'o',
            'linestyle': '--'
        },
        'IMED|TEC': {
            'color': '#8DA0CB',
            'marker': 'D',
            'linestyle': ':'
        },
        'CGEM-CESM': {
            'color': '#7570B3',
            'marker': 'p',
            'linestyle': '-.'
        },
        'GCAM-CHN': {
            'color': '#6A51A3',
            'marker': 'v',
            'linestyle': '--'
        }
    }

    custom_colors = ['#F5D4C7', '#C9BDEE']
    iea_color = '#8B0000'


    historical_years = [2005, 2010, 2015, 2020]
    projection_years = [2020, 2025, 2030, 2035]


    plt.figure(figsize=(5.3, 5))


    plt.gca().add_artist(
        mlines.Line2D([], [], color='black', lw=1.5, label='Historical data')
    )
    plt.gca().add_artist(
        mlines.Line2D([], [], color=iea_color, lw=2, label='IEA projection')
    )


    for scenario in scenarios:
        scenario_color = custom_colors[scenarios.index(scenario)]
        all_model_projection_data = []

        for model in models:

            model_data = df[
                (df['Scenario'] == scenario) &
                (df['Model'] == model) &
                (df['Variable'] == 'Emissions|GHGs')
            ]

            if model_data.empty:
                continue

            style = model_style[model]


            hist = [model_data[y].values[0] for y in historical_years]
            plt.plot(
                historical_years, hist,
                color='black', lw=1.5, alpha=0.7
            )


            proj = [model_data[y].values[0] for y in projection_years]

            if scenario != 'NDC':
                plt.plot(
                    projection_years, proj,
                    color=style['color'],
                    linestyle=style['linestyle'],
                    marker=style['marker'],
                    markersize=6,
                    alpha=0.9,
                    zorder=6,
                    label=model
                )

            all_model_projection_data.append(proj)


            if scenario == 'NDC-ADVANCED' and 'top' in model_data.columns:
                y_2035 = model_data[2035].values[0]
                y_top = model_data['top'].values[0]

                if not np.isnan(y_2035) and not np.isnan(y_top):
                    x_line = projection_years[-1] + 0.6 + models.index(model) * 0.48

                    plt.plot(
                        [x_line, x_line],
                        [y_2035, y_top],
                        color=style['color'],
                        linestyle=style['linestyle'],
                        lw=2,
                        alpha=0.9,
                        zorder=6
                    )


        arr = np.array(all_model_projection_data)
        p0 = np.nanpercentile(arr, 0, axis=0)
        p100 = np.nanpercentile(arr, 100, axis=0)

        if scenario == 'NDC':
            plt.fill_between(
                projection_years, p0, p100,
                color=scenario_color,
                alpha=0.0,
                zorder=2,
                label='NDC range'
            )
        else:
            plt.fill_between(
                projection_years, p0, p100,
                color=scenario_color,
                alpha=0.3,
                zorder=3,
                label='NDC-ADVANCED range'
            )


    plt.xlim(2020, 2039)
    plt.xticks(np.arange(2020, 2039, 5))
    plt.ylim(6, 14.2)

    plt.xticks(fontsize=13)
    plt.yticks(fontsize=13)

    plt.gca().spines['top'].set_visible(False)
    plt.gca().spines['right'].set_visible(False)

    #plt.legend(loc='lower left', fontsize=11)
    plt.tight_layout()
    plt.savefig(OUT_FIG / 'Fig2a_GHG_pathway.svg', dpi=300, bbox_inches='tight')
    pass  # pass  # non-interactive


# Fig.2b
# Data: input_data.xlsx / Demand_SW
def plot_2b() -> None:
    import pandas as pd
    import matplotlib.pyplot as plt
    import numpy as np


    apply_style()
    df = pd.read_excel(INPUT_DATA, sheet_name='Demand_SW')

    year = 2035
    models = [
        'REMIND-China', 'GCAM-CHN', 'IMED|TEC', 'E3METL-R',
        'GCAM-China-v6', 'MESSAGEix-China', 'CGEM-CESM'
    ]

    model_style = {
        'E3METL-R': {'color': '#4C72B0', 'marker': '*'},
        'REMIND-China': {'color': '#5DA5DA', 'marker': '^'},
        'MESSAGEix-China': {'color': '#1B9E77', 'marker': 's'},
        'GCAM-China-v6': {'color': '#59A14F', 'marker': 'o'},
        'IMED|TEC': {'color': '#8DA0CB', 'marker': 'D'},
        'CGEM-CESM': {'color': '#7570B3', 'marker': 'p'},
        'GCAM-CHN': {'color': '#6A51A3', 'marker': 'v'},
    }


    scenarios = ['NDC', 'NDC-ADVANCED']
    scenario_colors = {
        'NDC': '#C9BDEE',
        'NDC-ADVANCED': '#F5D4C7'
    }


    fig, ax = plt.subplots(figsize=(3.2, 6))
    positions = [-0.25, 0.25]

    for i, scenario in enumerate(scenarios):

        df_scenario = df[
            (df['Scenario'] == scenario) &
            (df['Model'].isin(models)) &
            (df['Variable'] == 'Capacity|Electricity|Solar&Wind')
        ]

        data = df_scenario[year].dropna().values

        box = ax.boxplot(
            data,
            positions=[positions[i]],
            widths=0.35,
            patch_artist=True,
            showfliers=False,
            whiskerprops=dict(color='black', linewidth=1.0),
            capprops=dict(color='none'),
            medianprops=dict(color='black', linewidth=2.0)
        )

        for patch in box['boxes']:
            patch.set_facecolor(scenario_colors[scenario])
            patch.set_edgecolor('black')


        x_pos = positions[i]
        rng = np.random.default_rng(42 + i)
        for model in models:
            model_rows = df_scenario[df_scenario['Model'] == model][year].dropna()
            if model_rows.empty:
                continue
            style = model_style[model]
            x_jitter = rng.uniform(-0.08, 0.08, size=len(model_rows))
            ax.scatter(
                np.full(len(model_rows), x_pos) + x_jitter,
                model_rows.values,
                color=style['color'],
                marker=style['marker'],
                s=50,
                edgecolors='none',
                zorder=5
            )


    ax.set_xticks(positions)
    ax.set_xticklabels(scenarios, fontsize=12)

    ax.set_ylabel('Solar and wind capacity (GW)', fontsize=14)
    ax.tick_params(axis='y', labelsize=14)


    ax.set_xlim(min(positions) - 0.3, max(positions) + 0.3)


    plt.tight_layout()
    plt.savefig(OUT_FIG / 'Fig2b_SW_capacity.svg', format='svg')
    pass  # pass  # non-interactive


# Fig.2c
# Data: input_data.xlsx / Demand_SW
def plot_2c() -> None:
    import pandas as pd
    import matplotlib.pyplot as plt
    import numpy as np


    apply_style()
    df = pd.read_excel(INPUT_DATA, sheet_name='Demand_SW')

    year = 2035
    models = [
        'REMIND-China', 'GCAM-CHN', 'IMED|TEC', 'E3METL-R',
        'GCAM-China-v6', 'MESSAGEix-China', 'CGEM-CESM'
    ]

    model_style = {
        'E3METL-R': {'color': '#4C72B0', 'marker': '*'},
        'REMIND-China': {'color': '#5DA5DA', 'marker': '^'},
        'MESSAGEix-China': {'color': '#1B9E77', 'marker': 's'},
        'GCAM-China-v6': {'color': '#59A14F', 'marker': 'o'},
        'IMED|TEC': {'color': '#8DA0CB', 'marker': 'D'},
        'CGEM-CESM': {'color': '#7570B3', 'marker': 'p'},
        'GCAM-CHN': {'color': '#6A51A3', 'marker': 'v'},
    }


    scenarios = ['NDC', 'NDC-ADVANCED']
    scenario_colors = {
        'NDC': '#C9BDEE',
        'NDC-ADVANCED': '#F5D4C7'
    }


    fig, ax = plt.subplots(figsize=(3, 6))
    positions = [-0.25, 0.25]

    for i, scenario in enumerate(scenarios):

        df_scenario = df[
            (df['Scenario'] == scenario) &
            (df['Model'].isin(models)) &
            (df['Variable'] == 'Elec_demand_growth')
        ]

        data = df_scenario[year].dropna().values

        box = ax.boxplot(
            data,
            positions=[positions[i]],
            widths=0.35,
            patch_artist=True,
            showfliers=False,
            whiskerprops=dict(color='black', linewidth=1.0),
            capprops=dict(color='none'),
            medianprops=dict(color='black', linewidth=2.0)
        )

        for patch in box['boxes']:
            patch.set_facecolor(scenario_colors[scenario])
            patch.set_edgecolor('black')


        x_pos = positions[i]
        rng = np.random.default_rng(42 + i)
        for model in models:
            model_rows = df_scenario[df_scenario['Model'] == model][year].dropna()
            if model_rows.empty:
                continue
            style = model_style[model]
            x_jitter = rng.uniform(-0.08, 0.08, size=len(model_rows))
            ax.scatter(
                np.full(len(model_rows), x_pos) + x_jitter,
                model_rows.values,
                color=style['color'],
                marker=style['marker'],
                s=50,
                edgecolors='none',
                zorder=5
            )


    ax.set_xticks(positions)
    ax.set_xticklabels(scenarios, fontsize=12)

    ax.set_ylabel('Electricity demand growth (%)', fontsize=14)
    ax.tick_params(axis='y', labelsize=14)


    ax.set_xlim(min(positions) - 0.3, max(positions) + 0.3)


    plt.tight_layout()
    plt.savefig(OUT_FIG / 'Fig2c_elec_demand_growth.svg', format='svg')
    pass  # pass  # non-interactive


# Fig.2d
# Data: input_data.xlsx / Energy_shares
def plot_2d() -> None:
    import pandas as pd
    import matplotlib.pyplot as plt
    import numpy as np


    apply_style()
    df = pd.read_excel(INPUT_DATA, sheet_name='Energy_shares')

    year = 2035

    models = [
        'REMIND-China', 'GCAM-CHN', 'IMED|TEC', 'E3METL-R',
        'GCAM-China-v6', 'MESSAGEix-China', 'CGEM-CESM'
    ]

    model_style = {
        'E3METL-R': {'color': '#4C72B0', 'marker': '*'},
        'REMIND-China': {'color': '#5DA5DA', 'marker': '^'},
        'MESSAGEix-China': {'color': '#1B9E77', 'marker': 's'},
        'GCAM-China-v6': {'color': '#59A14F', 'marker': 'o'},
        'IMED|TEC': {'color': '#8DA0CB', 'marker': 'D'},
        'CGEM-CESM': {'color': '#7570B3', 'marker': 'p'},
        'GCAM-CHN': {'color': '#6A51A3', 'marker': 'v'},
    }

    scenarios = ['NDC', 'NDC-ADVANCED']

    variables = [
        'Renewable capacity share',
        'Renewables electricity share',
        'Coal capacity share',
        'Gas capacity share'
    ]

    variable_labels = ['RenCap', 'RenElec', 'Coal', 'Gas']

    variable_colors = {
        'Renewable capacity share': '#F5D4C7',
        'Renewables electricity share': '#B0D3E2',
        'Coal capacity share': '#B0C4E4',
        'Gas capacity share': '#E0E0E0'
    }


    for scenario in scenarios:

        fig, ax = plt.subplots(figsize=(4.5, 6))

        positions = np.arange(len(variables))

        for i, var in enumerate(variables):
            df_var = df[
                (df['Scenario'] == scenario) &
                (df['Model'].isin(models)) &
                (df['Variable'] == var)
            ]

            data = df_var[year].dropna().values
            if len(data) == 0:
                continue

            box = ax.boxplot(
                data,
                positions=[positions[i]],
                widths=0.7,
                patch_artist=True,
                showfliers=False,
                whiskerprops=dict(color='black', linewidth=1.0),
                capprops=dict(color='none'),
                medianprops=dict(color='black', linewidth=2.0)
            )

            for patch in box['boxes']:
                patch.set_facecolor(variable_colors[var])
                patch.set_edgecolor('black')
                patch.set_alpha(1.0)


            x_pos = positions[i]
            rng = np.random.default_rng(42 + i)
            for model in models:
                model_rows = df_var[df_var['Model'] == model][year].dropna()
                if model_rows.empty:
                    continue
                style = model_style[model]
                x_jitter = rng.uniform(-0.12, 0.12, size=len(model_rows))
                ax.scatter(
                    np.full(len(model_rows), x_pos) + x_jitter,
                    model_rows.values,
                    color=style['color'],
                    marker=style['marker'],
                    s=50,
                    edgecolors='none',
                    zorder=5
                )


        ax.set_ylim(0, 90)
        ax.set_ylabel('Share (%)', fontsize=14)


        ax.set_xticks([])

        ax.tick_params(axis='y', labelsize=14)

        plt.tight_layout()

        plt.savefig(
            OUT_FIG / f'Fig2d_energy_shares_{scenario}_{year}.svg',
            format='svg'
        )
        pass  # pass  # non-interactive


def main() -> None:
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    apply_style()
    plot_2a_co2()
    plot_2a_ghg()
    plot_2b()
    plot_2c()
    plot_2d()


if __name__ == "__main__":
    main()
