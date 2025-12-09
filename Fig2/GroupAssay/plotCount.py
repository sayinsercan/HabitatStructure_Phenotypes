import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
import statsmodels.formula.api as smf
import numpy as np
from scipy.stats import mannwhitneyu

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
for i in range(1,4):
    file_path = os.path.join(base_path, f"Counts_Trial{i}.csv")
    df = pd.read_csv(file_path)
    all_data.append(df[['counts', 'condition', 'trial']])
 
combined_df = pd.concat(all_data, ignore_index=True)

# Plotting 
fig, ax = plt.subplots(figsize=(1.6, 0.9), dpi=300)
sns.violinplot(x="trial", y="counts", hue="condition", data=combined_df, split=True, palette=["#009999", "#66004d"], inner=None, gap=.1, cut=0, width=0.9,hue_order=["DIS", "CEN"])
plt.ylabel("Pair # [<= 5cm]")
plt.xticks([0,1,2],["T1","T2","T3"])
plt.xlabel("")
plt.ylim(0, 60)
plt.yticks([0,30,60])
# plt.legend(title="Experiment", bbox_to_anchor=(1.05, 0.9), loc="upper left")
plt.legend().set_visible(False)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_visible(False)
plt.savefig("g")
plt.show()


tests = ['counts']

# --- Make sure categorical types are set ---
combined_df["condition"] = combined_df["condition"].astype("category")
combined_df["trial"] = combined_df["trial"].astype("category")

for t in tests:
    # --- Mixed model ---
    model = smf.mixedlm(f"{t} ~ condition", 
                        data=combined_df, 
                        groups=combined_df["trial"], 
                        re_formula="~condition")   # (1 + condition | exp)
    result = model.fit(method="lbfgs")
    print(result.summary())
    
    # --- Coefficient table ---
    coef_table = pd.DataFrame({
        "term": result.params.index,
        "coef": result.params.values,
        "std_err": result.bse.values,
        "z_value": result.tvalues,
        "p_value": result.pvalues
    })
    coef_table["value"] = ""
    
    # --- Model fit statistics ---
    fit_stats = pd.DataFrame([
        {"term": "No_Observations", "value": result.nobs},
        {"term": "Method", "value": result.method},
        {"term": "No_Groups", "value": len(np.unique(result.model.groups))},
        {"term": "Scale", "value": result.scale},
        {"term": "Log-Likelihood", "value": result.llf},
        {"term": "Converged", "value": result.converged}
    ])
    for col in ["coef", "std_err", "z_value", "p_value"]:
        fit_stats[col] = ""
    fit_stats = fit_stats[["term","coef","std_err","z_value","p_value","value"]]
    
    # --- Mann–Whitney U tests per replicate ---
    print("\nMann-Whitney U tests per replicate:")
    mw_rows = []
    for rep in combined_df["trial"].cat.categories:
        sub = combined_df[combined_df["trial"] == rep]
        
        # adjust label if your control is "Cen"
        ctrl = sub[sub["condition"].str.lower().str.strip().isin(["cen","control"])][t]
        dis  = sub[sub["condition"].str.lower().str.strip() == "dis"][t]
        
        if len(ctrl) > 0 and len(dis) > 0:
            U, p = mannwhitneyu(ctrl, dis, alternative="two-sided")
            row = {
                "term": f"Mann-Whitney_{rep}",
                "coef": "",
                "std_err": "",
                "z_value": "",
                "p_value": p,
                "value": f"U={U:.2f}, median(C)={np.median(ctrl):.2f}, median(D)={np.median(dis):.2f}"
            }
            mw_rows.append(row)
            print(f"  Replicate {rep}: {row['value']}, p={p:.4f}")
    
    mw_df = pd.DataFrame(mw_rows, columns=["term","coef","std_err","z_value","p_value","value"])
    
    # --- Final combine ---
    final = pd.concat([coef_table, fit_stats, mw_df], ignore_index=True)
    
    # --- Save ---
    outpath = f"E:\\Maddy\\Fig2\\Output\\GroupAsay_{t}_mixedlm_full_results.csv"
    final.to_csv(outpath, index=False)
    print(f"Saved results including Mann–Whitney tests to {outpath}")
