import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
import glob
import multiprocessing
import os
    
# Define the input folders for the two conditions and the output directory.
folder_CEN = r"...\CEN"
folder_DIS = r"...\DIS"
output_folder = r"..."

# Conditions to process. Each corresponds to a different spatial filtering window
# and clustering behavior.
con = ["DIS","CEN"] 

# Function to process one TSV file under the specified condition.
def process_tsv_file(filename, cond, folder):
 
    # Lists for frame-wise summary statistics
    meanCounts, stdCounts, maxCounts  = [], [], [] 
    
    # Load data. The sample shows comma-separated values, so sep=',' is used.
    df = pd.read_csv(filename, sep=',')
    
    # Remove rows containing all-zero coordinates, representing invalid data points.
    df_filtered = df[~((df[' x'] == 0.000) & (df[' y'] == 0.000) & (df[' z'] == 0.000))]

    # Apply condition-specific spatial filters to restrict the domain of interest.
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

    # Detect extreme outliers by coordinate quantiles and recenter coordinates around
    # the dataset’s central region.
    lb_x, ub_x = df_filtered[' x'].quantile([0.001, 0.999])
    lb_y, ub_y = df_filtered[' y'].quantile([0.001, 0.999])
    df_mask = df_filtered.query("` x` >= @lb_x and ` x` <= @ub_x and ` y` >= @lb_y and ` y` <= @ub_y")
    centerX = (df_mask[' x'].min() + df_mask[' x'].max()) / 2
    centerY = (df_mask[' y'].min() + df_mask[' y'].max()) / 2

    # Subtract the computed center from x and y coordinates to normalize positions.
    df_filtered.loc[:, " x"] -= centerX
    df_filtered.loc[:, " y"] -= centerY 

    # Tolerance used when identifying persistent points between consecutive frames.
    tolerance = 2.0
    
    prev_frame_coords = None
    all_same_points = []
    
    # Iterate through frames in steps of 5. Identify stable points by comparing each frame
    # with the previous one using pairwise distances.
    for i in range(5, 9000, 5):
        fdf = df_filtered[df_filtered["frame"] == i]

        # Remove points too far from the center (>580).
        distancetoCenter = np.sqrt((fdf[" x"])**2 + (fdf[" y"])**2)
        fdf = fdf[distancetoCenter < 580]
        
        # Rounded coordinates help stabilize matching between frames.
        current_frame_coords = np.round(fdf[[' x', ' y']].values, 2)
        
        if prev_frame_coords is not None:
            # Compute pairwise distances and retain points matching within tolerance.
            distances = cdist(current_frame_coords, prev_frame_coords)
            same_points = current_frame_coords[np.any(distances <= tolerance, axis=1)]
            all_same_points.append(same_points)
        
        prev_frame_coords = current_frame_coords
    
    # If matching points exist, cluster them to obtain median cluster centers.
    if all_same_points:
        all_same_points = np.vstack(all_same_points)

        # DIS uses multiple clusters; CEN uses a single cluster.
        n_clusters = 17 if cond == "DIS" else 1
        kmeans = KMeans(n_clusters=n_clusters, random_state=0).fit(all_same_points)

        # Compute median coordinate for each cluster to get stable reference points.
        median_points = []
        for cluster in np.unique(kmeans.labels_):
            cluster_points = all_same_points[kmeans.labels_ == cluster]
            median_points.append(np.median(cluster_points, axis=0))
        median_points = np.array(median_points)

        # Exclude points too close to median locations from all remaining data,
        # as they represent persistent/central features rather than transient ones.
        rounded_df = np.round(df_filtered[[' x', ' y']], 2).values
        distances_to_medians = cdist(rounded_df, median_points)
        mask = np.all(distances_to_medians > tolerance, axis=1)
        df_filtered = df_filtered[mask]
 
    # Set condition-specific neighborhood radius for counting points around each median.
    if cond == "CEN":
        distance_threshold = 180
    if cond == "DIS":
        distance_threshold = 80

    # For each frame, compute statistics of counts around median points.
    for i in range(5, 9000, 5):
        fdf = df_filtered[df_filtered["frame"] == i]

        # Round coordinates for distance comparisons.
        current_frame_coords = np.round(fdf[[' x', ' y']].values, 3)
        
        counts = []
        for median in median_points:
            # Count how many points fall within the radius of the median cluster (minus 1
            # to exclude the median itself).
            distances_to_median = np.sqrt((current_frame_coords[:, 0] - median[0])**2 +
                                          (current_frame_coords[:, 1] - median[1])**2)
            count_within_threshold = np.sum(distances_to_median <= distance_threshold) - 1
            counts.append(count_within_threshold)

        # Aggregate frame-level metrics.
        meanCounts.append(np.mean(counts))
        stdCounts.append(np.std(counts)) 
        maxCounts.append(np.max(counts)) 
    
    # Prepare result table for this file.
    prefix = filename.split("\\")[-1].split("_")[0]
    result_df = pd.DataFrame({"Mean_Count": meanCounts, "Std_Count": stdCounts, "Max_Count": maxCounts})
    
    # Save output to the specified folder.
    result_df.to_csv(output_folder, index=False)
    
# Launch parallel processing for all files in each condition.
def main():
    for cond in con:
        if cond == "CEN":
            folder = folder_CEN
        elif cond == "DIS":
            folder = folder_DIS
        
        file_pattern = os.path.join(folder, "*.tsv")
        tsv_files = glob.glob(file_pattern)

        # Use six worker processes to run the analysis in parallel.
        with multiprocessing.Pool(processes=6) as pool:
            pool.starmap(process_tsv_file, [(filename, cond, folder) for filename in tsv_files])

if __name__ == '__main__':
    main()
 