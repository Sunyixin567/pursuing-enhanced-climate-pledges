# Pursuing enhanced climate pledges: Consistency between updated NDCs and net zero

Code and processed input data to reproduce manuscript figures (Figs. 1–6).

## Requirements

```bash
pip install -r requirements.txt
```

Python 3.9+

## Layout

```
NC_code/
  README.md
  requirements.txt
  data/
    input_data.xlsx
  code/
    paths.py
    style.py
    calc_fig6.py
    plot_fig1.py
    plot_fig2.py
    plot_fig3.py
    plot_fig4.py
    plot_fig5.py
    plot_fig6.py
    run_all.py
  outputs/
    calc/
    figures/
```

## How to run

From the package root, install dependencies once, then run all figures:

```bash
pip install -r requirements.txt
cd code
python run_all.py
```

`run_all.py` first runs `calc_fig6.py` (writes tables under `outputs/calc/`), then `plot_fig1.py` … `plot_fig6.py` (writes figures under `outputs/figures/`).

To regenerate one figure only (still from the `code/` directory):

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
2. Fig.6 metrics: `calc_fig6.py` → `outputs/calc/`
3. Figures: `plot_fig*.py` → `outputs/figures/`

Deterministic given `input_data.xlsx` (no random seeds).
