# Pursuing enhanced climate pledges: Consistency between updated NDCs and net zero

This repository provides the **code and processed input data** to reproduce Figs. 1–6 of the manuscript *Pursuing enhanced climate pledges: Consistency between updated NDCs and net zero*.

The package compares multi-model IAM pathways for China under NDC, NDC-ADVANCED, LT-LEDS, and NET-ZERO scenarios, covering energy-system indicators, sectoral mitigation contributions, emission-intensity changes, and feasibility metrics.

## Contents

| Path | Description |
|------|-------------|
| `data/input_data.xlsx` | Processed multi-model inputs used by all figure scripts |
| `code/` | Python scripts to calculate Fig. 6 metrics and plot Figs. 1–6 |
| `outputs/` | Generated tables (`calc/`) and figures (`figures/`; created when scripts are run) |

## Requirements

- Python 3.9+
- Dependencies in `requirements.txt`

```bash
pip install -r requirements.txt
```

## How to run

From the repository root:

```bash
pip install -r requirements.txt
cd code
python run_all.py
```

`run_all.py` first runs `calc_fig6.py` (writes tables under `outputs/calc/`), then `plot_fig1.py` … `plot_fig6.py` (writes figures under `outputs/figures/`).

To regenerate one figure only (from the `code/` directory):

```bash
python plot_fig1.py
python plot_fig2.py
python plot_fig3.py
python plot_fig4.py
python plot_fig5.py
python calc_fig6.py
python plot_fig6.py
```

## Data flow

1. Inputs: `data/input_data.xlsx` only  
2. Fig. 6 metrics: `calc_fig6.py` → `outputs/calc/`  
3. Figures: `plot_fig*.py` → `outputs/figures/`  

Results are deterministic given `input_data.xlsx` (no random seeds).

## Citation

If you use this repository, please cite the associated manuscript:

> *Pursuing enhanced climate pledges: Consistency between updated NDCs and net zero*

A Zenodo DOI will be added here after the archive is published.
