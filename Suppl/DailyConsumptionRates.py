import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Data
data = {
    "Day": list(range(1, 21)),
    "T1_CEN": [0.7286, 0.6540, 0.6815, 0.7120, 0.7270, 0.7180, 0.7062, 0.6986, 0.7540, 0.7892, 0.7615, 0.8433, 0.8333, 0.8444, 0.9160, 0.7867, 0.7562, 0.7945, 0.7644, 0.7442],
    "T1_DIS": [0.6242, 0.6377, 0.6065, 0.6212, 0.5933, 0.6335, 0.6356, 0.6737, 0.6719, 0.6452, 0.6512, 0.7157, 0.6847, 0.7186, 0.6897, 0.6433, 0.6939, 0.7117, 0.7632, 0.7609],
    "T3_CEN": [1.0972, 1.1319, 1.1017, 1.1509, 1.1056, 1.1263, 1.0874, 1.0736, 1.1371, 1.0779, 1.1115, 1.1463, 1.0763, 1.1109, 1.1358, 1.0919, 1.0980, 1.1425, 1.0819, 1.1182],
    "T3_DIS": [1.1093, 1.0964, 1.1029, 1.1427, 1.1020, 1.1475, 1.1233, 1.1733, 1.1131, 1.1329, 1.1754, 1.1160, 1.1533, 1.1048, 1.1586, 1.1293, 1.1405, 1.1701, 1.0975, 1.1383],
}


# Build the dataframe
df = pd.DataFrame({
    "Value": data["T1_CEN"] + data["T1_DIS"] + data["T3_CEN"] + data["T3_DIS"],
    "Condition": ["CEN"] * 20 + ["DIS"] * 20 + ["CEN"] * 20 + ["DIS"] * 20,
    "TRIALNUM": [1] * 40 + [3] * 40
})



plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 2,
    'font.family': 'Arial',
    'font.size': 8
})

fig, ax = plt.subplots(figsize=(0.9, 1.8),dpi=300)
sns.violinplot(
    data=df,
    x="TRIALNUM",
    y="Value",
    hue="Condition",
    split=True,
    inner=None,
    palette=["#009999", "#66004d"],
    cut=0,
    hue_order=["DIS", "CEN"]
)

plt.ylabel("Daily Consumption Rates")
ax.set_xlabel("")
ax.set_xticks([0, 1], labels=["T1", "T3"])
ax.set_yticks([0.00,0.75,1.50])
ax.spines['top'].set_visible(False)
ax.spines['bottom'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.legend().set_visible(False)
plt.savefig(r")
plt.show()


"#009999",