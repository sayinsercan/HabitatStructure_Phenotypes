import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
import numpy as np
import statsmodels.formula.api as smf
# Plotting setup
plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 2,
    'font.family': 'Arial',
    'font.size': 8
})
paltt=["#009999", "#66004d"]

# Set the base path
base_path = r""

# Collect data into a DataFrame (long format with file number and group)
all_data = []

# Process CEN files
for i in range(1, 48):
    file_path = os.path.join(base_path, f"20_CEN_intermediatespeeds_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i  # Add file number column
    df['Group'] = 'CEN'    # Add group column
    df['exp'] = 0
    all_data.append(df[['Mean_Speed', 'File Number', 'Group', 'exp']])
 
# Process DIS files
for i in range(1, 48):
    file_path = os.path.join(base_path, f"20_DIS_intermediatespeeds_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i  # Add file number column
    df['Group'] = 'DIS'    # Add group column
    df['exp'] = 0
    all_data.append(df[['Mean_Speed', 'File Number', 'Group', 'exp']])

# Combine all data into a single DataFrame
combined_df = pd.concat(all_data, ignore_index=True)

# Plot using seaborn lineplot (automatically calculates mean and CI per file number per group)
fig, ax = plt.subplots(figsize=(1.6, 0.9), dpi=300)
sns.lineplot(x='File Number', y='Mean_Speed', hue='Group', data=combined_df, ci=95,palette=paltt,hue_order=["DIS", "CEN"]) 
ax.axvspan(16, 40, color='lightgrey', alpha=0.5)
plt.ylabel('Mean Speed [cm/s]')
plt.xlabel('Time [Hours]')
plt.ylim(0,5)
plt.yticks([0,5])
plt.xticks([0,15,30])
plt.xticks([0,20,40],["00:00","10:00","20:00"],rotation=90)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.legend().set_visible(False)
plt.savefig(r"")
plt.show()

# Set the base path
base_path = r""

# Collect data into a DataFrame (long format with file number and group)
all_data2 = []

# Process CEN files
for i in range(1, 42):
    file_path = os.path.join(base_path, f"21_CEN_intermediatespeeds_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i  # Add file number column
    df['Group'] = 'CEN'    # Add group column
    df['exp'] = 1
    all_data2.append(df[['Mean_Speed', 'File Number', 'Group', 'exp']])

# Process DIS files
for i in range(1, 42):
    file_path = os.path.join(base_path, f"21_DIS_intermediatespeeds_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i  # Add file number column
    df['Group'] = 'DIS'    # Add group column
    df['exp'] = 1
    all_data2.append(df[['Mean_Speed', 'File Number', 'Group', 'exp']])

# Combine all data into a single DataFrame
combined_df2 = pd.concat(all_data2, ignore_index=True)


# Set the base path
base_path = r""

# Collect data into a DataFrame (long format with file number and group)
all_data3 = []

# Process CEN files
for i in range(1, 48):
    file_path = os.path.join(base_path, f"22_CEN_intermediatespeeds_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i  # Add file number column
    df['Group'] = 'CEN'    # Add group column
    df['exp'] = 2
    all_data3.append(df[['Mean_Speed', 'File Number', 'Group', 'exp']])

# Process DIS files
for i in range(1, 48):
    file_path = os.path.join(base_path, f"22_DIS_intermediatespeeds_{i:02d}.csv")
    df = pd.read_csv(file_path)
    df['File Number'] = i  # Add file number column
    df['Group'] = 'DIS'    # Add group column
    df['exp'] = 2
    all_data3.append(df[['Mean_Speed', 'File Number', 'Group', 'exp']])

# Combine all data into a single DataFrame
combined_df3 = pd.concat(all_data3, ignore_index=True)

stacked_data = pd.concat([combined_df, combined_df2, combined_df3], ignore_index=True)


# Plotting stacked violin plot for trial2 and trial3
fig, ax = plt.subplots(figsize=(1.6, 0.9), dpi=300)

sns.violinplot(x="exp", y="Mean_Speed", hue="Group", data=stacked_data, split=True, palette=["#009999", "#66004d"], inner=None, gap=.1, cut=0, width=0.9,hue_order=["DIS", "CEN"])

# Plot settings
plt.ylabel("Mean Speed [cm/s]")
plt.xticks([0,1,2],["D20","D21","D22"])
plt.xlabel("")
plt.ylim(0, 8)
plt.yticks([0,4,8])
# plt.legend(title="Experiment", bbox_to_anchor=(1.05, 0.9), loc="upper left")
plt.legend().set_visible(False)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_visible(False)
plt.savefig("")
plt.show()

stacked_data = stacked_data.drop(columns=["File Number"], errors="ignore")

downsampled = (
    stacked_data.groupby(["exp", "Group"], group_keys=False)
    .apply(lambda g: g.iloc[::600])  # keep every 600th row
    .reset_index(drop=True)
)

# --- Refit the model on downsampled data ---
downsampled["Group"] = downsampled["Group"].astype("category")
downsampled["exp"] = downsampled["exp"].astype("category")

model = smf.mixedlm("Mean_Speed ~ Group",
                    data=downsampled,
                    groups=downsampled["exp"])
result = model.fit()    

# --- Coefficient table ---
coef_table = pd.DataFrame({
    "term": result.params.index,
    "coef": result.params.values,
    "std_err": result.bse.values,
    "z_value": result.tvalues,
    "p_value": result.pvalues
})

# --- Model fit statistics (metadata block, wide row) ---
fit_stats = pd.DataFrame([{
    "No_Observations": result.nobs,
    "Method": result.method,
    "No_Groups": len(np.unique(result.model.groups)),
    "Scale": result.scale,
    "Log-Likelihood": result.llf,
    "Converged": result.converged
}])

# --- Combine into single CSV ---
# add a blank separator row
blank = pd.DataFrame([[""] * coef_table.shape[1]], columns=coef_table.columns)

# put coefficients first, then blank row, then fit stats
combined = pd.concat([coef_table, blank], ignore_index=True)

# append fit stats as new rows (long format at bottom)
fit_stats_long = fit_stats.melt(var_name="term", value_name="value")
fit_stats_long["coef"] = ""
fit_stats_long["std_err"] = ""
fit_stats_long["z_value"] = ""
fit_stats_long["p_value"] = ""

# reorder columns to match coef_table
fit_stats_long = fit_stats_long[["term", "coef", "std_err", "z_value", "p_value", "value"]]

# final combine
final = pd.concat([combined, fit_stats_long], ignore_index=True)

# save
final.to_csv(r"", index=False)

