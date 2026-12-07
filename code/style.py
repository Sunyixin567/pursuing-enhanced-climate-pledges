# Shared matplotlib defaults
from __future__ import annotations

import matplotlib.pyplot as plt


def apply_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial"],
            "axes.unicode_minus": False,
            "font.size": 12,
        }
    )
