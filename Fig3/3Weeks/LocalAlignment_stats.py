import numpy as np
import pandas as pd
import statsmodels.formula.api as smf


hours = ['0900','1700']
for h in hours:

    # --- Load CSV properly ---
    df = pd.read_csv(f'')

    threshold = 0.8
    combined_df = (
        df.groupby(["condition", "day"])
          .apply(lambda g: (g["cosine_distance"] > threshold).mean())  # fraction
          .reset_index(name="fraction_cosine_distance")
    )
    tests = ['fraction_cosine_distance']
    for t in tests:
        
        # --- Convert to categorical ---
        combined_df["condition"] = combined_df["condition"].astype("category")
        combined_df["day"] = combined_df["day"].astype("category")
            
        # --- Fit mixed effects model (using mean only) ---
        model = smf.mixedlm(f"{t} ~ condition",
                            data=combined_df,
                            groups=combined_df["day"])
        # result = model.fit()
        result = model.fit(reml=True, method="powell")
        print(result.summary())
        
        # --- Coefficient table ---
        coef_table = pd.DataFrame({
            "term": result.params.index,
            "coef": result.params.values,
            "std_err": result.bse.values,
            "z_value": result.tvalues,
            "p_value": result.pvalues
        })
        
        # --- Model fit statistics ---
        fit_stats = pd.DataFrame([{
            "No_Observations": result.nobs,
            "Method": result.method,
            "No_Groups": len(np.unique(result.model.groups)),
            "Scale": result.scale,
            "Log-Likelihood": result.llf,
            "Converged": result.converged
        }])
        
        # --- Combine results ---
        blank = pd.DataFrame([[""] * coef_table.shape[1]], columns=coef_table.columns)
        combined = pd.concat([coef_table, blank], ignore_index=True)
        
        fit_stats_long = fit_stats.melt(var_name="term", value_name="value")
        fit_stats_long["coef"] = ""
        fit_stats_long["std_err"] = ""
        fit_stats_long["z_value"] = ""
        fit_stats_long["p_value"] = ""
        fit_stats_long = fit_stats_long[["term", "coef", "std_err", "z_value", "p_value", "value"]]
        
        final = pd.concat([combined, fit_stats_long], ignore_index=True)
        
        # --- Save ---
        outfile = f""
        final.to_csv(outfile, index=False)
        
        print(f"Saved results to {outfile}")
