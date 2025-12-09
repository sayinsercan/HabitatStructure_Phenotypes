import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
import glob
import multiprocessing
import os
import matplotlib.pyplot as plt

# Input folders for two conditions
folder_CEN = r"...\CEN"
folder_DIS = r"...\DIS"
output_folder = r"..."
con = ["DIS", "CEN"]   # Analysis runs for both conditions


def process_tsv_file(filename, cond, folder):

    df = pd.read_csv(filename, sep=',')  # Read TSV exported as CSV

    # Remove rows where all coordinates are zero (invalid points)
    df_filtered = df[~((df[' x'] == 0.000) & (df[' y'] == 0.000) & (df[' z'] == 0.000))]

    # Apply condition-specific spatial cropping windows
    if cond == "DIS":
        df_filtered = df_filtered[
            (df_filtered[' x'] > -500) & (df_filtered[' x'] < 1000) &
            (df_filtered[' y'] > -1800) & (df_filtered[' y'] < 0)
        ]
    else:  # CEN
        df_filtered = df_filtered[
            (df_filtered[' x'] > -400) & (df_filtered[' x'] < 1200) &
            (df_filtered[' y'] > 200) & (df_filtered[' y'] < 1800)
        ]

    # Robust boundary trimming using quantiles to remove extreme outliers
    lb_x, ub_x = df_filtered[' x'].quantile([0.001, 0.999])
    lb_y, ub_y = df_filtered[' y'].quantile([0.001, 0.999])

    # Crop again using robust bounds
    df_mask = df_filtered.query("` x` >= @lb_x and ` x` <= @ub_x and ` y` >= @lb_y and ` y` <= @ub_y")

    # Compute center point from bounding box
    centerX = (df_mask[' x'].min() + df_mask[' x'].max()) / 2
    centerY = (df_mask[' y'].min() + df_mask[' y'].max()) / 2

    # Recenter coordinates around (0,0)
    df_filtered.loc[:, " x"] -= centerX
    df_filtered.loc[:, " y"] -= centerY

    # Tolerance for identifying same persistent points between frames
    tolerance = 2.0

    prev_frame_coords = None
    all_same_points = []

    # Loop through frames to identify persistent points
    for i in range(5, 9000, 5):

        f2 = df_filtered[df_filtered["frame"] == i]

        # Compute distance from center
        distancetoCenter = np.sqrt((f2[" x"])**2 + (f2[" y"])**2)

        # Keep only points within a radius (suppress outer points)
        fdf = f2[distancetoCenter < 580]

        # Rounded coordinates for matching
        current_frame_coords = np.round(fdf[[' x', ' y']].values, 2)

        if prev_frame_coords is not None and len(current_frame_coords) > 0:

            # Compute all pairwise distances to previous frame
            distances = cdist(current_frame_coords, prev_frame_coords)

            # Points that have a matching neighbor within tolerance
            same_points = current_frame_coords[np.any(distances <= tolerance, axis=1)]

            if len(same_points) > 0:
                all_same_points.append(same_points)

        prev_frame_coords = current_frame_coords

    # Cluster persistent points and remove them from data
    median_points = None
    if all_same_points:

        # Combine all persistent points across frames
        all_same_points = np.vstack(all_same_points)

        # Number of clusters depends on condition
        desired_clusters = 17 if cond == "DIS" else 1
        n_clusters = min(desired_clusters, len(all_same_points))

        if n_clusters > 0:

            # Cluster persistent points
            kmeans = KMeans(n_clusters=n_clusters, random_state=0, n_init="auto").fit(all_same_points)

            median_points = []

            # Compute median of each cluster (cluster centroid substitute)
            for cluster in np.unique(kmeans.labels_):
                cluster_points = all_same_points[kmeans.labels_ == cluster]
                median_points.append(np.median(cluster_points, axis=0))

            median_points = np.array(median_points)

            # Remove coordinates that match median cluster locations
            rounded_df = np.round(df_filtered[[' x', ' y']], 2).values
            distances_to_medians = cdist(rounded_df, median_points)
            mask = np.all(distances_to_medians > tolerance, axis=1)
            df_filtered = df_filtered[mask]

    # Thresholds for filtering movements
    if cond == "CEN":
        distance_threshold = 180.0
    else:
        distance_threshold = 80.0

    speed_threshold = 4.8             # minimum movement to count
    max_distance_threshold = 96.0     # maximum allowed movement

    prev_coords = None
    intermediatephis = []   # store directional statistic

    # Track movement frame-by-frame
    for idx in range(5, 9000, 5):

        f2 = df_filtered[df_filtered["frame"] == idx]

        # Empty frame → reset previous reference
        if len(f2) == 0:
            prev_coords = None
            continue

        coords = f2[[" x", " y"]].values

        # Filter by radius from origin
        dist_to_origin = np.sqrt(coords[:, 0]**2 + coords[:, 1]**2)
        keep_mask = dist_to_origin < 600

        # Remove points close to median cluster centers
        if median_points is not None and len(median_points) > 0:
            d_to_medians = cdist(coords, median_points)
            far_enough = np.all(d_to_medians > distance_threshold, axis=1)
            keep_mask = keep_mask & far_enough

        coords = coords[keep_mask]
        curr_coords = np.round(coords, 3)

        # Compute movement only if previous frame exists
        if prev_coords is not None and len(prev_coords) > 0 and len(curr_coords) > 0:

            distances = cdist(prev_coords, curr_coords)

            # Best matches
            min_distances = np.min(distances, axis=1)
            min_indices = np.argmin(distances, axis=1)

            # Identify ambiguous mappings (same point matched by multiple previous points)
            unique_min_indices, counts = np.unique(min_indices, return_counts=True)
            non_unique_indices = unique_min_indices[counts > 1]
            non_unique_min_distances = min_distances[np.isin(min_indices, non_unique_indices)]

            # Remove ambiguous matches
            exclude_indices = np.where(np.isin(min_distances, non_unique_min_distances))[0]
            all_indices = np.arange(len(min_distances))
            valid_indices = np.setdiff1d(all_indices, exclude_indices)

            # Keep only pairs with reasonable movement
            moving_indices = valid_indices[
                np.where(
                    (min_distances[valid_indices] > speed_threshold) &
                    (min_distances[valid_indices] < max_distance_threshold)
                )
            ]

            # Compute alignment statistic phi if enough valid points
            if len(moving_indices) > 1:

                chi = []
                for i_move in moving_indices:

                    # Direction from origin
                    theta = np.arctan2(prev_coords[i_move, 1], prev_coords[i_move, 0])

                    # Movement direction
                    dx = curr_coords[min_indices[i_move], 0] - prev_coords[i_move, 0]
                    dy = curr_coords[min_indices[i_move], 1] - prev_coords[i_move, 1]
                    alpha = np.arctan2(dy, dx)

                    # Angular difference mapped to [-pi, pi]
                    chi.append(np.arcsin(np.sin(theta - alpha)))

                if len(chi) > 0:
                    chi = np.array(chi)

                    # Normalized mean turning angle
                    phi = (2 / len(chi)) * np.sum(chi) / np.pi
                    intermediatephis.append(np.abs(phi))

        prev_coords = curr_coords

    # Extract file prefix and save results
    prefix = filename.split("\\")[-1].split("_")[0]
    result_df = pd.DataFrame({"Mean_Phi": intermediatephis})

    os.makedirs(output_folder, exist_ok=True)

    output_file = os.path.join(output_folder, f"20_{cond}_intermediatephis_{prefix}.csv")
    result_df.to_csv(output_file, index=False)

def main():
    for cond in con:
        if cond == "CEN":
            folder = folder_CEN
        elif cond == "DIS":
            folder = folder_DIS
        
        file_pattern = os.path.join(folder, "*.tsv")
        tsv_files = glob.glob(file_pattern)

        # Create a pool of workers to process each file
        with multiprocessing.Pool(processes=6) as pool:
            pool.starmap(process_tsv_file, [(filename, cond, folder) for filename in tsv_files])

if __name__ == '__main__':
    main()

