import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Data
data = {
    "Day": list(range(1, 22)),
    "T1_CEN": [0.0000, 0.0091, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0367, 0.0190, 0.0388, 0.0000, 0.0505, 0.0213, 0.0326, 0.0112, 0.0000, 0.0000, 0.0341, 0.0118, 0.0000, 0.0000],
    "T1_DIS": [0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0091, 0.0092, 0.0000, 0.0000, 0.0000, 0.0370, 0.0481, 0.0303, 0.0000, 0.0000, 0.0000, 0.0312, 0.0323, 0.0000, 0.0000],
    "T2_CEN": [0.0000, 0.0100, 0.0000, 0.0000, 0.0152, 0.0154, 0.0156, 0.0159, 0.0269, 0.0276, 0.0114, 0.0172, 0.0117, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000],
    "T2_DIS": [0.0000, 0.0000, 0.0200, 0.0051, 0.0205, 0.0157, 0.0319, 0.0000, 0.0000, 0.0165, 0.0168, 0.0170, 0.0289, 0.0179, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000],
    "T3_CEN": [0.0000, 0.0083, 0.0168, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000],
    "T3_DIS": [0.0000, 0.0000, 0.0167, 0.0169, 0.0000, 0.0172, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000],
}

df = pd.DataFrame(data)

# Final cumulative values (sum over all days)
final_cum = {
    "Trial": ["T1", "T2", "T3"],
    "CEN": [df["T1_CEN"].sum(), df["T2_CEN"].sum(), df["T3_CEN"].sum()],
    "DIS": [df["T1_DIS"].sum(), df["T2_DIS"].sum(), df["T3_DIS"].sum()],
}

bar_df = pd.DataFrame(final_cum)

# Plotting
x = np.arange(len(bar_df["Trial"]))  # the label locations
width = 0.35  # the width of the bars


plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 2,
    'font.family': 'Arial',
    'font.size': 8
})

fig, ax = plt.subplots(figsize=(1.2, 1.8),dpi=300)

bars1 = ax.bar(x - width/2, bar_df["DIS"], width, label="DIS", color="#009999")
bars2 = ax.bar(x + width/2, bar_df["CEN"], width, label="CEN", color="#66004d")
# Labels and formatting
ax.set_xlabel("")
ax.set_ylabel("Total Death Rates")
ax.set_xticks(x)
ax.set_xticklabels(bar_df["Trial"])
ax.set_yticks([0.00,0.15,0.30])
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_visible(False)
plt.legend().set_visible(False)
plt.savefig(r"")
plt.show()


