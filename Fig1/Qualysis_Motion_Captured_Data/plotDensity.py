import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.spatial.distance import cdist
from scipy.ndimage import gaussian_filter
from sklearn.cluster import KMeans
import glob
import os

# Set plotting parameters for consistent figure style
plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 2,
    'font.family': 'Arial',
    'font.size': 8
})

# Color palette (unused but defined for potential future use)
paltt = ["#009999", "#66004d"]

# Input folders and output directory
folder_CEN = r"...\CEN"
folder_DIS = r"...\DIS"
output_folder = r"..."

# List of conditions to run; controls filtering and cluster count
con = ["DIS","CEN"] 

def process_tsv_file(filename, cond, folder): 
    # Read file
    df = pd.read_csv(filename, sep=',')

    # Remove points at exact (0,0,0)
    df_filtered = df[~((df[' x'] == 0.000) & (df[' y'] == 0.000) & (df[' z'] == 0.000))]

    # Condition-specific spatial filtering
    if cond == "DIS":
        df_filtered = df_filtered[
            (df_filtered[' x'] > -500) & (df_filtered[' x'] < 1000) &
            (df_filtered[' y'] > -1800) & (df_filtered[' y'] < 0)
        ]
    else:
        df_filtered = df_filtered[
            (df_filtered[' x'] > -400) & (df_filtered[' x'] < 1200) &
            (df_filtered[' y'] > 200)  & (df_filtered[' y'] < 1800)
        ]

    # Remove extreme outliers using quantiles
    lb_x, ub_x = df_filtered[' x'].quantile([0.001, 0.999])
    lb_y, ub_y = df_filtered[' y'].quantile([0.001, 0.999])
    df_mask = df_filtered.query("` x` >= @lb_x and ` x` <= @ub_x and ` y` >= @lb_y and ` y` <= @ub_y")

    # Re-center cloud around midpoint of bounding region
    centerX = (df_mask[' x'].min() + df_mask[' x'].max()) / 2
    centerY = (df_mask[' y'].min() + df_mask[' y'].max()) / 2
    df_filtered[' x'] -= centerX
    df_filtered[' y'] -= centerY

    # Detect recurrent / static median points over time
    tolerance = 2.0
    prev_frame_coords = None
    all_same_points = []

    # Loop over frames, every 5 units, up to frame 9000
    for i in range(5, 9000, 5):
        f2 = df_filtered[df_filtered["frame"] == i]

        # Apply radius threshold to restrict region
        distancetoCenter = np.sqrt((f2[" x"])**2 + (f2[" y"])**2)
        f2 = f2[distancetoCenter < 580]

        # Round coordinates to reduce noise and discretize
        current_frame_coords = np.round(f2[[' x', ' y']].values, 2)

        # Compare with previous frame to find persistent points
        if prev_frame_coords is not None:
            distances = cdist(current_frame_coords, prev_frame_coords)
            same_points = current_frame_coords[np.any(distances <= tolerance, axis=1)]
            all_same_points.append(same_points)

        prev_frame_coords = current_frame_coords

    # If persistent points were found, cluster and remove them
    if all_same_points:
        all_same_points = np.vstack(all_same_points)

        # Number of clusters varies by condition
        n_clusters = 17 if cond == "DIS" else 1
        kmeans = KMeans(n_clusters=n_clusters, random_state=0).fit(all_same_points)

        # Compute median point for each cluster
        median_points = []
        for cluster in np.unique(kmeans.labels_):
            cluster_points = all_same_points[kmeans.labels_ == cluster]
            median_points.append(np.median(cluster_points, axis=0))
        median_points = np.array(median_points)

        # Remove points near median points so they don't affect histogram
        rounded_df = np.round(df_filtered[[' x', ' y']], 2).values
        distances_to_medians = cdist(rounded_df, median_points)
        mask = np.all(distances_to_medians > tolerance, axis=1)
        df_filtered = df_filtered[mask]

    # Compute 2D histogram (density normalized)
    hist, xedges, yedges = np.histogram2d(
        df_filtered[' x'], df_filtered[' y'],
        bins=[100, 100],
        range=[[-1000, 1000], [-1000, 1000]],
        density=True
    )

    # Smooth histogram to improve visualization
    sigma = 2
    smoothed_hist = gaussian_filter(hist, sigma)

    # Extract file prefix for naming
    pref = os.path.basename(filename).split("_")[0]

    # Create figure
    fig, ax = plt.subplots(figsize=(1.1, 1.1), dpi=300)
    ax.spines['top'].set_visible(True)
    ax.spines['right'].set_visible(True)
    ax.spines['left'].set_visible(True)
    ax.spines['bottom'].set_visible(True)

    # Plot heatmap
    c = ax.pcolormesh(xedges, yedges, smoothed_hist.T, cmap='magma', rasterized=True)

    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_aspect('equal')

    # Output path (empty string placeholder left unchanged)
    save_path = f""
    plt.savefig(save_path, bbox_inches='tight')
    #plt.show()
    plt.close()
    # print(f"Saved: {save_path}")  # Optional debug output

# Run processing for each condition and sample subset of files
for cond in con:
    folder = folder_CEN if cond == "CEN" else folder_DIS
    file_pattern = os.path.join(folder, "*.tsv")
    tsv_files = glob.glob(file_pattern)

    # Process every 6th file
    for t in tsv_files[::6]:
        process_tsv_file(t, cond, folder)
