import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
import numpy as np

# Configure plot aesthetics
plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 2,
    'font.family': 'Arial',
    'font.size': 8
})
paltt=["#009999", "#66004d"]  # Color palette

# Base directory containing CSV files
base_path = r" "

# List for storing all loaded data (Experiment 20)
all_data = []

# Load CEN data for Experiment 20
for i in range(1, 48):
    file_path = os.path.join(base_path, f"20_CEN_intermediatecounts_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i       # Identify file index
    df['Group'] = 'CEN'         # Mark as CEN group
    df['exp'] = 0               # Experiment label
    all_data.append(df[['Mean_Count', 'Std Count', 'Max_Count', 'File Number', 'Group', 'exp']])

# Load DIS data for Experiment 20
for i in range(1, 48):
    file_path = os.path.join(base_path, f"20_DIS_intermediatecounts_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'DIS'
    df['exp'] = 0
    all_data.append(df[['Mean_Count', 'Std Count', 'Max_Count', 'File Number', 'Group', 'exp']])

# Combine into a single DataFrame
combined_df = pd.concat(all_data, ignore_index=True)

# Plot mean and max count over time for Experiment 20
fig, ax = plt.subplots(figsize=(1.6, 0.9), dpi=300)

# Mean counts with CI
sns.lineplot(x='File Number', y='Mean_Count', hue='Group', data=combined_df,
             ci=95, palette=paltt, hue_order=["DIS", "CEN"])

# Max counts with point markers
sns.lineplot(x='File Number', y='Max_Count', hue='Group', data=combined_df,
             ci=95, palette=paltt, hue_order=["DIS", "CEN"], marker='.', linestyle='')

# Highlighting a time region
ax.axvspan(16, 40, color='lightgrey', alpha=0.5)

plt.ylabel('Mean Locust # on Patch')
plt.xlabel('Time [Hours]')
plt.xticks([0,20,40], ["00:00", "10:00", "20:00"], rotation=90)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.legend().set_visible(False)
plt.savefig(r"")
plt.show()

# Load Experiment 21
base_path = r" "
all_data2 = []

# Load CEN data for Experiment 21
for i in range(1, 42):
    file_path = os.path.join(base_path, f"21_CEN_intermediatecounts_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'CEN'
    df['exp'] = 1               # Experiment label
    all_data2.append(df[['Mean_Count', 'Std Count', 'Max_Count', 'File Number', 'Group', 'exp']])

# Load DIS data for Experiment 21
for i in range(1, 42):
    file_path = os.path.join(base_path, f"21_DIS_intermediatecounts_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'DIS'
    df['exp'] = 1
    all_data2.append(df[['Mean_Count', 'Std Count', 'Max_Count', 'File Number', 'Group', 'exp']])

# Combine
combined_df2 = pd.concat(all_data2, ignore_index=True)

# Load Experiment 22
base_path = r" "
all_data3 = []

# Load CEN data for Experiment 22
for i in range(1, 48):
    file_path = os.path.join(base_path, f"22_CEN_intermediatecounts_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'CEN'
    df['exp'] = 2
    all_data3.append(df[['Mean_Count', 'Std Count', 'Max_Count', 'File Number', 'Group', 'exp']])

# Load DIS data for Experiment 22
for i in range(1, 48):
    file_path = os.path.join(base_path, f"22_DIS_intermediatecounts_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i
    df['Group'] = 'DIS'
    df['exp'] = 2
    all_data3.append(df[['Mean_Count', 'Std Count', 'Max_Count', 'File Number', 'Group', 'exp']])

# Combine
combined_df3 = pd.concat(all_data3, ignore_index=True)

# Stack all experiments into one DataFrame
stacked_data = pd.concat([combined_df, combined_df2, combined_df3], ignore_index=True)

# Violin plot comparing groups across the three experiments
fig, ax = plt.subplots(figsize=(1.6, 0.9), dpi=300)

sns.violinplot(x="exp", y="Mean_Count", hue="Group",
               data=stacked_data, split=True,
               palette=["#009999", "#66004d"],
               inner=None, gap=.1, cut=0, width=0.9,
               hue_order=["DIS", "CEN"])

plt.ylabel('Mean Locust # on Patch')
plt.xticks([0,1,2], ["D20", "D21", "D22"])
plt.xlabel("")
plt.ylim(0, 60)
plt.yticks([0,30,60])
plt.legend().set_visible(False)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_visible(False)
plt.savefig(" ")
plt.show()

# Standardize naming (no-op but keeps compatibility)
stacked_data = stacked_data.rename(columns={"Mean_Count": "Mean_Count"})

# Downsample rows to reduce model fitting load
downsampled = (
    stacked_data.groupby(["exp", "Group"], group_keys=False)
    .apply(lambda g: g.iloc[::600])  # Keep every 600th row
    .reset_index(drop=True)
)

# Convert to categorical for mixed model
downsampled["Group"] = downsampled["Group"].astype("category")
downsampled["exp"] = downsampled["exp"].astype("category")

# Fit linear mixed effects model with random intercepts per experiment
model = smf.mixedlm("Mean_Count ~ Group",
                    data=downsampled,
                    groups=downsampled["exp"])
result = model.fit()
print(result.summary())

# Build coefficient table
coef_table = pd.DataFrame({
    "term": result.params.index,
    "coef": result.params.values,
    "std_err": result.bse.values,
    "z_value": result.tvalues,
    "p_value": result.pvalues
})

# Collect model fit statistics
fit_stats = pd.DataFrame([{
    "No_Observations": result.nobs,
    "Method": result.method,
    "No_Groups": len(np.unique(result.model.groups)),
    "Scale": result.scale,
    "Log-Likelihood": result.llf,
    "Converged": result.converged
}])

# Create blank separator row for CSV readability
blank = pd.DataFrame([[""] * coef_table.shape[1]], columns=coef_table.columns)

# Concatenate coefficients + blank line
combined = pd.concat([coef_table, blank], ignore_index=True)

# Convert fit statistics to long format for appending
fit_stats_long = fit_stats.melt(var_name="term", value_name="value")
fit_stats_long["coef"] = ""
fit_stats_long["std_err"] = ""
fit_stats_long["z_value"] = ""
fit_stats_long["p_value"] = ""

# Ensure column order matches coefficient table
fit_stats_long = fit_stats_long[["term", "coef", "std_err", "z_value", "p_value", "value"]]

# Final combined output
final = pd.concat([combined, fit_stats_long], ignore_index=True)

# Save results to CSV
final.to_csv(r" ", index=False)
