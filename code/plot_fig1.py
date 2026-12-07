# Fig.1
from __future__ import annotations

from paths import INPUT_DATA, OUT_CALC, OUT_FIG
from style import apply_style


# Fig.1a
# Data: input_data.xlsx / RE_electricity
def plot_1a() -> None:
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


    df = pd.read_excel(INPUT_DATA, sheet_name='RE_electricity')

    variable = 'Secondary Energy|Electricity|Renewables'
    ar6_component_vars = [
        'Secondary Energy|Electricity|Hydro',
        'Secondary Energy|Electricity|Solar',
        'Secondary Energy|Electricity|Wind',
    ]

    scenarios = ['NDC']
    models = [
        'E3METL-R', 'REMIND-China', 'MESSAGEix-China',
        'GCAM-China-v6', 'IMED|TEC', 'CGEM-CESM', 'GCAM-CHN',
    ]

    model_colors = {
        'E3METL-R': '#4C72B0',
        'REMIND-China': '#5DA5DA',
        'MESSAGEix-China': '#1B9E77',
        'GCAM-China-v6': '#59A14F',
        'IMED|TEC': '#8DA0CB',
        'CGEM-CESM': '#7570B3',
        'GCAM-CHN': '#6A51A3',
    }

    markers = ['*', '^', 's', 'o', 'D', 'p', 'v']
    line_styles = ['-', '--', '-.', ':']
    custom_colors = ['#C9BDEE', '#6639a6', '#521262']

    plt.figure(figsize=(6.3, 6))

    historical_years = [2005, 2010, 2015, 2020]
    projection_years = [2020, 2025, 2030, 2035]
    all_years = historical_years + [y for y in projection_years if y not in historical_years]


    ar6_df = df[(df['Model'] == 'AR6') & (df['Variable'].isin(ar6_component_vars))].copy()
    year_cols = [y for y in all_years if y in df.columns]
    ar6_renewables = (
        ar6_df.groupby('Scenario', as_index=False)[year_cols]
        .sum(min_count=1)
    )

    for _, row in ar6_renewables.iterrows():
        years, values = [], []
        for year in year_cols:
            val = row[year]
            if pd.notna(val):
                years.append(year)
                values.append(val)
        if years:
            plt.plot(
                years, values,
                color='lightgray',
                linewidth=0.8,
                alpha=0.45,
                zorder=0,
            )


    historical_line = mlines.Line2D(
        [], [], color='black', linestyle='-',
        linewidth=1.5, alpha=0.7, label='Historical Data',
    )
    plt.gca().add_artist(historical_line)


    for scenario in scenarios:
        scenario_color = custom_colors[scenarios.index(scenario)]
        all_model_projection_data = []

        for idx, model in enumerate(models):
            model_data = df[
                (df['Scenario'] == scenario)
                & (df['Model'] == model)
                & (df['Variable'] == variable)
            ]

            if model_data.empty:
                print(f'Missing data: scenario={scenario}, model={model}')
                continue

            historical_emissions = [
                model_data[year].values[0] if year in model_data.columns else np.nan
                for year in historical_years
            ]
            projection_emissions = [
                model_data[year].values[0] if year in model_data.columns else np.nan
                for year in projection_years
            ]

            if not all(np.isnan(historical_emissions)):
                plt.plot(
                    historical_years, historical_emissions,
                    color='black', linestyle='-', linewidth=1.5, alpha=0.7,
                )

            if not all(np.isnan(projection_emissions)):
                plt.plot(
                    projection_years, projection_emissions,
                    alpha=0.9, color=model_colors[model],
                    linestyle=line_styles[idx % len(line_styles)],
                    marker=markers[idx % len(markers)], markersize=6,
                    label=f'{model}',
                )

            all_model_projection_data.append(projection_emissions)

        if not all_model_projection_data:
            print(f'Scenario {scenario}: no usable projection data')
            continue

        all_model_projection_data = np.array(all_model_projection_data, dtype=float)
        p0 = np.nanpercentile(all_model_projection_data, 0, axis=0)
        p100 = np.nanpercentile(all_model_projection_data, 100, axis=0)

        plt.fill_between(
            projection_years, p0, p100,
            color=scenario_color, alpha=0.3,
            label=f'{scenario} 0-100% Range',
        )

    plt.tight_layout()
    plt.gca().spines['top'].set_visible(False)
    plt.gca().spines['right'].set_visible(False)

    plt.xticks(fontsize=14)
    plt.yticks(fontsize=14)
    plt.xlim(historical_years[0], projection_years[-1] + 1)
    plt.ylim(0, 50)

    #plt.legend(loc='upper left', fontsize=11)
    plt.savefig(OUT_FIG / 'Fig1a_renewable_electricity.svg',
        format='svg', dpi=300, bbox_inches='tight',
    )
    pass  # pass  # non-interactive


# Fig.1b
# Data: input_data.xlsx / Nonfossil_share
def plot_1b() -> None:
    import pandas as pd
    import matplotlib.pyplot as plt
    import seaborn as sns
    import numpy as np

    apply_style()
    df = pd.read_excel(INPUT_DATA, sheet_name='Nonfossil_share')
    df = df[df['Scenario'] == 'NDC']


    models = ['E3METL-R', 'REMIND-China', 'MESSAGEix-China', 'GCAM-China-v6', 'IMED|TEC', 'CGEM-CESM', 'GCAM-CHN']

    model_colors = {
        'E3METL-R':     '#4C72B0',
        'REMIND-China': '#5DA5DA',
        'MESSAGEix-China': '#1B9E77',
        'GCAM-China-v6': '#59A14F',
        'IMED|TEC':     '#8DA0CB',
        'CGEM-CESM':    '#7570B3',
        'GCAM-CHN':     '#6A51A3'
    }

    markers = ['*', '^', 's', 'o', 'D', 'p', 'v']
    year = 2030

    plt.figure(figsize=(1.75, 6))



    df_ar6 = pd.read_excel(INPUT_DATA, sheet_name='Nonfossil_share')
    df_ar6 = df_ar6[(df_ar6['Model'] == 'AR6') & (df_ar6[year].notna())]

    for idx, (_, row) in enumerate(df_ar6.iterrows()):
        y_val = row[year]

        plt.hlines(
            y=y_val,
            xmin=-0.4,
            xmax=0.4,
            colors='#D3D3D3',
            linewidth=0.8,
            alpha=0.8,
            zorder=0
        )




    data = df[df['Model'].isin(models)][year].dropna()
    bar_width = 0.8


    p0 = data.min()
    p17 = np.percentile(data, 17)
    p33 = np.percentile(data, 33)
    p50 = np.percentile(data, 50)
    p67 = np.percentile(data, 67)
    p83 = np.percentile(data, 83)
    p100 = data.max()


    plt.bar(
        x=0, height=p100-p0, bottom=p0,
        width=0.8, color='#7A69D3', alpha=0.2, align='center'
    )
    plt.bar(
        x=0, height=p83-p17, bottom=p17,
        width=0.8, color='#7A69D3', alpha=0.4, align='center'
    )
    plt.bar(
        x=0, height=p67-p33, bottom=p33,
        width=0.8, color='#7A69D3', alpha=0.6, align='center'
    )


    half_width = bar_width / 2
    plt.plot([-half_width, half_width], [p50, p50],
             color='#7A69D3', linestyle='-', linewidth=2)


    for idx, model in enumerate(models):
        model_data = df[df['Model'] == model][year].dropna()
        if model_data.empty:
            continue
        plt.scatter(
            x=[0] * len(model_data),
            y=model_data,
            color=model_colors[model],
            marker=markers[idx % len(markers)],
            s=50,
            edgecolors='none',
            zorder=5,
            label=model
        )


    plt.gca().spines[['right', 'top']].set_visible(False)
    plt.ylim(0, 0.6)
    plt.xticks([])
    plt.yticks(fontsize=14)
    plt.xlabel('')
    plt.ylabel('')

    plt.tight_layout()
    plt.savefig(OUT_FIG / 'Fig1b_nonfossil_share.svg', format='svg')
    pass  # pass  # non-interactive


# Fig.1c
# Data: input_data.xlsx / CO2_intensity, AR6_CO2_intensity
def plot_1c() -> None:
    import pandas as pd
    import matplotlib.pyplot as plt
    import seaborn as sns
    import numpy as np

    apply_style()
    df = pd.read_excel(INPUT_DATA, sheet_name='CO2_intensity')
    df = df[df['Scenario'] == 'NDC']


    models = ['E3METL-R', 'REMIND-China', 'MESSAGEix-China', 'GCAM-China-v6', 'IMED|TEC', 'CGEM-CESM', 'GCAM-CHN']

    model_colors = {
        'E3METL-R':     '#4C72B0',
        'REMIND-China': '#5DA5DA',
        'MESSAGEix-China': '#1B9E77',
        'GCAM-China-v6': '#59A14F',
        'IMED|TEC':     '#8DA0CB',
        'CGEM-CESM':    '#7570B3',
        'GCAM-CHN':     '#6A51A3'
    }

    markers = ['*', '^', 's', 'o', 'D', 'p', 'v']
    year = 2030

    plt.figure(figsize=(1.75, 6))



    df_ar6 = pd.read_excel(INPUT_DATA, sheet_name='AR6_CO2_intensity')
    df_ar6 = df_ar6[(df_ar6['Model'] == 'AR6') & (df_ar6[year].notna())]

    for idx, (_, row) in enumerate(df_ar6.iterrows()):
        y_val = row[year]

        plt.hlines(
            y=y_val,
            xmin=-0.4,
            xmax=0.4,
            colors='#D3D3D3',
            linewidth=0.8,
            alpha=0.8,
            zorder=0
        )


    data = df[df['Model'].isin(models)][year].dropna()
    bar_width = 0.8


    p0 = data.min()
    p17 = np.percentile(data, 17)
    p33 = np.percentile(data, 33)
    p50 = np.percentile(data, 50)
    p67 = np.percentile(data, 67)
    p83 = np.percentile(data, 83)
    p100 = data.max()


    plt.bar(
        x=0, 
        height=p100-p0, 
        bottom=p0,
        width=0.8, 
        color='#8497B0',
        alpha=0.3,
        align='center'
    )

    plt.bar(
        x=0, 
        height=p83-p17, 
        bottom=p17,
        width=0.8, 
        color='#8497B0',
        alpha=0.4,
        align='center'
    )

    plt.bar(
        x=0, 
        height=p67-p33, 
        bottom=p33,
        width=0.8, 
        color='#8497B0',
        alpha=0.6,
        align='center'
    )


    half_width = bar_width / 2
    plt.plot([-half_width, half_width], [p50, p50], color='grey', linestyle='-', linewidth=2)


    for idx, model in enumerate(models):
        model_data = df[df['Model'] == model][year].dropna()
        if model_data.empty:
            continue
        plt.scatter(
            x=[0] * len(model_data),
            y=model_data,
            color=model_colors[model],
            marker=markers[idx % len(markers)],
            s=50,
            edgecolors='none',
            zorder=5,
            label=model
        )


    plt.gca().spines[['right', 'top']].set_visible(False)
    plt.ylim(0, 1)
    plt.xticks([])
    plt.yticks(fontsize=14)
    plt.xlabel('')
    plt.ylabel('')


    #plt.legend(
    #    bbox_to_anchor=(1.05, 1), 
    #    loc='upper left', 
    #    frameon=False, 
    #    fontsize=12
    #)


    #plt.text(0.5, p17, '17%', ha='left', va='center', fontsize=10)
    #plt.text(0.5, p33, '33%', ha='left', va='center', fontsize=10)

    #plt.text(0.5, p67, '67%', ha='left', va='center', fontsize=10)
    #plt.text(0.5, p83, '83%', ha='left', va='center', fontsize=10)


    plt.tight_layout()
    plt.savefig(OUT_FIG / 'Fig1c_CO2_intensity.svg', format='svg')
    pass  # pass  # non-interactive


# Fig.1d
# Data: input_data.xlsx / SW_capacity
def plot_1d() -> None:
    import pandas as pd
    import matplotlib.pyplot as plt
    import numpy as np
    import matplotlib.lines as mlines
    from matplotlib.patches import Ellipse

    apply_style()
    df = pd.read_excel(INPUT_DATA, sheet_name='SW_capacity')


    scenarios = ['NDC']
    models = ['E3METL-R', 'REMIND-China', 'MESSAGEix-China', 'GCAM-China-v6', 'IMED|TEC', 'CGEM-CESM','GCAM-CHN']


    model_colors = {
        'E3METL-R':     '#4C72B0',
        'REMIND-China': '#5DA5DA',
        'MESSAGEix-China': '#1B9E77',
        'GCAM-China-v6': '#59A14F',
        'IMED|TEC':     '#8DA0CB',
        'CGEM-CESM':    '#7570B3',
        'GCAM-CHN':     '#6A51A3'
    }


    markers = ['*', '^', 's', 'o', 'D', 'p', 'v']
    line_styles = ['-', '--', '-.', ':', '-.']
    custom_colors = ['#FF6909', '#6639a6', '#521262']
    iea_color = '#3490de'


    plt.figure(figsize=(4, 6))



    df_ar6 = df[(df['Model'] == 'AR6') & (df['Variable'] == 'Capacity|Electricity|Solar&Wind')]


    ar6_years = [2015, 2020, 2025, 2030]

    for _, row in df_ar6.iterrows():
        yvals = []
        for y in ar6_years:
            if y in df_ar6.columns:
                yvals.append(row[y])
            else:
                yvals.append(np.nan)


        plt.plot(
            ar6_years, yvals,
            color='#C0C0C0',
            linewidth=0.6,
            alpha=0.3,
            zorder=0
        )


    historical_years = [2015, 2020]
    projection_years = [ 2020, 2025, 2030, 2035]
    real_year = [2025]


    for scenario in scenarios:
        scenario_color = custom_colors[scenarios.index(scenario)]
        all_model_projection_data = []


        for idx, model in enumerate(models):

            model_data = df[(df['Scenario'] == scenario) & 
                            (df['Model'] == model) & 
                            (df['Variable'] == 'Capacity|Electricity|Solar&Wind')]


            if model_data.empty:
                print(f"Missing data: scenario={scenario}, model={model}")
                continue


            historical_emissions = []
            for year in historical_years:
                if year in model_data.columns:
                    historical_emissions.append(model_data[year].values[0])
                else:
                    print(f"Year column missing: {year}")
                    historical_emissions.append(np.nan)


            projection_emissions = []
            for year in projection_years:
                if year in model_data.columns:
                    projection_emissions.append(model_data[year].values[0])
                else:
                    print(f"Year column missing: {year}")
                    projection_emissions.append(np.nan)


            if not all(np.isnan(historical_emissions)):
                plt.plot(historical_years, historical_emissions, color='black', 
                         linestyle='-', linewidth=1.5, alpha=0.7)



            marker_years = [2025, 2030]
            for y in marker_years:
                if y in model_data.columns and not pd.isna(model_data[y].values[0]):
                    plt.scatter(
                        x=y,
                        y=model_data[y].values[0],
                        color=model_colors[model],
                        marker=markers[idx % len(markers)],
                        s=50,
                        edgecolors='none',
                        zorder=5,
                        clip_on=False,
                        label=model if (scenario == scenarios[0] and y == 2025) else None
                    )


            all_model_projection_data.append(projection_emissions)


        if not all_model_projection_data:
            print(f"Scenario {scenario}: no usable projection data")
            continue


        all_model_projection_data = np.array(all_model_projection_data)


        p0 = np.nanpercentile(all_model_projection_data, 0, axis=0)
        p17 = np.nanpercentile(all_model_projection_data, 17, axis=0)
        p33 = np.nanpercentile(all_model_projection_data, 33, axis=0)
        p50 = np.nanpercentile(all_model_projection_data, 50, axis=0)
        p67 = np.nanpercentile(all_model_projection_data, 67, axis=0)
        p83 = np.nanpercentile(all_model_projection_data, 83, axis=0)
        p100 = np.nanpercentile(all_model_projection_data, 100, axis=0)


        plt.fill_between(projection_years, p0, p100, color='orange', alpha=0.3, 
                         label=f'{scenario} 0-100% Range')


        plt.fill_between(projection_years, p17, p83, color='#FC8920', alpha=0.4, 
                         label=f'{scenario} 17-83% Range')


        plt.fill_between(projection_years, p33, p67, color=scenario_color, alpha=0.3, 
                         label=f'{scenario} 33-67% Range')


        plt.plot(projection_years, p50, color=scenario_color, linestyle='-', linewidth=2.5,
                label=f'{scenario} Median')


    real = 1206


    plt.scatter(real_year, real, color='white', edgecolor='purple', 
                s=30, zorder=5)



    historical_line = mlines.Line2D([], [], color='black', linestyle='-', 
                                   linewidth=1.5, alpha=0.7, label='Historical Data')
    plt.gca().add_artist(historical_line)



    #plt.title('CO₂ Emissions Projections', fontsize=16)
    plt.xlabel('Year', fontsize=14)
    plt.ylabel('Soalr and Wind capacity (GW)', fontsize=14)
    #plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()

    plt.gca().spines['top'].set_visible(False)
    plt.gca().spines['right'].set_visible(False)


    plt.xticks(fontsize=14)
    plt.yticks(fontsize=14)
    plt.xlim(2015, 2030)
    plt.ylim(0,3000)

    plt.xticks([2015, 2020, 2025, 2030], fontsize=14)

    #plt.legend(loc='upper left', fontsize=11)


    plt.savefig(OUT_FIG / 'Fig1d_SW_capacity.svg', format='svg', dpi=300, bbox_inches='tight')


    pass  # pass  # non-interactive


def main() -> None:
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    apply_style()
    plot_1a()
    plot_1b()
    plot_1c()
    plot_1d()


if __name__ == "__main__":
    main()
