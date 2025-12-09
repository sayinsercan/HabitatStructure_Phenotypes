import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
import statsmodels.formula.api as smf
import numpy as np

# Configure plotting aesthetics
plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 2,
    'font.family': 'Arial',
    'font.size': 8
})
paltt=["#009999", "#66004d"]

# Base directory for input CSV files
base_path = r""

# Initialize list to store all datasets (Experiment 20; full range)
all_data = []

# Load CEN files (Exp 20)
for i in range(1, 48):
    file_path = os.path.join(base_path, f"20_CEN_intermediatephis_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i            # Track file index
    df['Group'] = 'CEN'              # Label experimental group
    df['exp'] = 0                    # Experiment ID
    all_data.append(df[['Mean_Phi', 'File Number', 'Group', 'exp']])

# Load DIS files (Exp 20)
for i in range(1, 48):
    file_path = os.path.join(base_path, f"20_DIS_intermediatephis_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'DIS'
    df['exp'] = 0
    all_data.append(df[['Mean_Phi', 'File Number', 'Group', 'exp']])

# Merge into a single dataframe
combined_df = pd.concat(all_data, ignore_index=True)

# Plot time-series median trends with confidence intervals
fig, ax = plt.subplots(figsize=(1.6, 0.9), dpi=300)
sns.lineplot(
    x='File Number', y='Mean_Phi', hue='Group', data=combined_df,
    ci=95, palette=paltt, estimator='median', hue_order=["DIS", "CEN"]
)
ax.axvspan(16, 40, color='lightgrey', alpha=0.5)  # Highlight specific time window
plt.ylabel('Median Alignment')
plt.xlabel('Time [Hours]')
plt.ylim(0,1)
plt.yticks([0,1])
plt.xticks([0,20,40],["00:00","10:00","20:00"],rotation=90)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.legend().set_visible(False)
plt.savefig(r" ")
plt.show()


# Re-collect data but limited to hours 30–40 (Experiment 20)
all_data = []

# CEN subset
for i in range(30, 41):
    file_path = os.path.join(base_path, f"20_CEN_intermediatephis_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'CEN'
    df['exp'] = 0
    all_data.append(df[['Mean_Phi', 'File Number', 'Group', 'exp']])

# DIS subset
for i in range(30, 41):
    file_path = os.path.join(base_path, f"20_DIS_intermediatephis_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'DIS'
    df['exp'] = 0
    all_data.append(df[['Mean_Phi', 'File Number', 'Group', 'exp']])

# Merge subset
combined_df = pd.concat(all_data, ignore_index=True)


# Load Experiment 21 data
all_data2 = []
for i in range(30, 41):
    file_path = os.path.join(base_path, f"21_CEN_intermediatephis_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'CEN'
    df['exp'] = 1
    all_data2.append(df[['Mean_Phi', 'File Number', 'Group', 'exp']])

for i in range(30, 41):
    file_path = os.path.join(base_path, f"21_DIS_intermediatephis_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'DIS'
    df['exp'] = 1
    all_data2.append(df[['Mean_Phi', 'File Number', 'Group', 'exp']])

combined_df2 = pd.concat(all_data2, ignore_index=True)


# Load Experiment 22 data
all_data3 = []
for i in range(30, 41):
    file_path = os.path.join(base_path, f"22_CEN_intermediatephis_{i:02d}_v3.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'CEN'
    df['exp'] = 2
    all_data3.append(df[['Mean_Phi', 'File Number', 'Group', 'exp']])

for i in range(30, 41):
    file_path = os.path.join(base_path, f"22_DIS_intermediatephis_{i:02d}_v3.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'DIS'
    df['exp'] = 2
    all_data3.append(df[['Mean_Phi', 'File Number', 'Group', 'exp']])

combined_df3 = pd.concat(all_data3, ignore_index=True)

# Combine experiments 20–22 for violin plotting and modeling
stacked_data = pd.concat([combined_df, combined_df2, combined_df3], ignore_index=True)

# Violin plot to compare distributions across experiments and groups
fig, ax = plt.subplots(figsize=(1.6, 0.9), dpi=300)
sns.violinplot(
    x="exp", y="Mean_Phi", hue="Group", data=stacked_data,
    split=True, palette=["#009999", "#66004d"], inner=None,
    gap=.1, cut=0, width=0.9, hue_order=["DIS", "CEN"]
)

plt.ylabel("Median Alingment\n[15:00-20:00]")
plt.xticks([0,1,2],["D20","D21","D22"])
plt.xlabel("")
plt.ylim(0, 1)
plt.yticks([0,1])
plt.legend().set_visible(False)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_visible(False)
plt.savefig("")
plt.show()

# Downsample data to reduce autocorrelation and dataset size
downsampled = (
    stacked_data.groupby(["exp", "Group"], group_keys=False)
    .apply(lambda g: g.iloc[::600])  # periodic systematic sampling
    .reset_index(drop=True)
)

# Convert to categorical for mixed model
downsampled["Group"] = downsampled["Group"].astype("category")
downsampled["exp"] = downsampled["exp"].astype("category")

# Fit random-intercept mixed model: Group effect, random intercept per experiment
model = smf.mixedlm(
    "Mean_Phi ~ Group",
    data=downsampled,
    groups=downsampled["exp"]
)
result = model.fit()
print(result.summary())

# Build coefficient table for output
coef_table = pd.DataFrame({
    "term": result.params.index,
    "coef": result.params.values,
    "std_err": result.bse.values,
    "z_value": result.tvalues,
    "p_value": result.pvalues
})

# Extract fit statistics in a structured block
fit_stats = pd.DataFrame([{
    "No_Observations": result.nobs,
    "Method": result.method,
    "No_Groups": len(np.unique(result.model.groups)),
    "Scale": result.scale,
    "Log-Likelihood": result.llf,
    "Converged": result.converged
}])

# Blank row for visual separation
blank = pd.DataFrame([[""] * coef_table.shape[1]], columns=coef_table.columns)

# Combine coefficient and metadata sections
combined = pd.concat([coef_table, blank], ignore_index=True)

# Convert fit statistics to long layout for CSV export
fit_stats_long = fit_stats.melt(var_name="term", value_name="value")
fit_stats_long["coef"] = ""
fit_stats_long["std_err"] = ""
fit_stats_long["z_value"] = ""
fit_stats_long["p_value"] = ""
fit_stats_long = fit_stats_long[["term", "coef", "std_err", "z_value", "p_value", "value"]]

# Final output assembly
final = pd.concat([combined, fit_stats_long], ignore_index=True)

# Save output table
final.to_csv(r"", index=False)
