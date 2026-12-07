# Run Fig.6 calculations then main-text Figs. 1-6 plotting
from __future__ import annotations

import matplotlib.pyplot as plt

import calc_fig6
import plot_fig1
import plot_fig2
import plot_fig3
import plot_fig4
import plot_fig5
import plot_fig6


def main() -> None:
    print("==== calc_fig6 ====")
    calc_fig6.main()
    for mod in (plot_fig1, plot_fig2, plot_fig3, plot_fig4, plot_fig5, plot_fig6):
        print(f"==== {mod.__name__} ====")
        mod.main()
        plt.close("all")
    print("All scripts finished successfully.")


if __name__ == "__main__":
    main()
