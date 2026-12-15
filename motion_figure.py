"""Plot the two motion signals from the recorded vessel trials."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

docs = Path("docs")
rows = [line.split() for line in (docs / "tracking-trials.txt").read_text().splitlines()[3:]]
labels = ["Steady course", "One vessel turns", "One bad fix", "Shared position error",
          "All vessels turn", "Gap on steady course", "Turn during gap"]
y = np.arange(len(rows))
fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
for offset, column, color, label in [(-.18, 3, "#1c405b", "Vessel alone"),
                                     (.18, 4, "#008270", "Relative to four peers")]:
    values = [100 * float(row[column]) for row in rows]
    bars = ax.barh(y + offset, values, height=.32, color=color, label=label)
    ax.bar_label(bars, fmt="%.1f%%", padding=4, fontsize=9)
ax.set_yticks(y, labels)
ax.invert_yaxis()
ax.set_xlim(0, 85)
ax.set_xlabel("Trials with an alert in six reports (%)")
ax.set_title("What disappears when we subtract shared motion?", loc="left", weight="bold", pad=38)
ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1), ncol=2)
ax.spines[:].set_visible(False)
ax.tick_params(length=0)
ax.set_axisbelow(True)
ax.grid(axis="x", color="#dce5ea")
fig.savefig(docs / "tracking.png", dpi=145)
