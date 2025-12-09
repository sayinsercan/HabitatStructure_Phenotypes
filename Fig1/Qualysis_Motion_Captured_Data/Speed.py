import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.spatial.distance import cdist
import glob
import multiprocessing
import os

# Define the folders
folder_CEN = r"...\CEN"
folder_DIS = r"...\DIS"
output_folder = r"..."

# Choose condition
con = ["DIS","CEN"] 

# Function to process each TSV file
def process_tsv_file(filename, cond, folder):
    intermediatespeeds = []       # store mean speeds per frame step
    
    df = pd.read_csv(filename, sep=',')  # read file
    print(filename)
    
    speed_threshold = 4.8         # min allowed displacement
    max_distance_threshold = 96   # max allowed displacement
    prev_coords = None            # previous frame positions

    # remove zero coordinates (invalid points)
    fdf = df[~((df[' x'] == 0.000) & (df[' y'] == 0.000) & (df[' z'] == 0.000))]

    # apply spatial filtering based on condition
    if cond == "DIS":
        fdf = fdf[
            (fdf[' x'] > -500) & (fdf[' x'] < 1000) &
            (fdf[' y'] > -1800) & (fdf[' y'] < 0)
        ]
    else:
        fdf = fdf[
            (fdf[' x'] > -400) & (fdf[' x'] < 1200) &
            (fdf[' y'] > 200)  & (fdf[' y'] < 1800)
        ]

    # quantile-based bounding to remove outliers
    lb_x, ub_x = fdf[' x'].quantile([0.001, 0.999])
    lb_y, ub_y = fdf[' y'].quantile([0.001, 0.999])
    
    # filter using quantiles and compute geometric center
    df_mask = fdf.query("` x` >= @lb_x and ` x` <= @ub_x and ` y` >= @lb_y and ` y` <= @ub_y")
    centerX = (df_mask[' x'].min() + df_mask[' x'].max()) / 2
    centerY = (df_mask[' y'].min() + df_mask[' y'].max()) / 2
  
    # recenter coordinates around computed center
    fdf.loc[:, " x"] -= centerX
    fdf.loc[:, " y"] -= centerY 

    # iterate through frames in steps of 5 until frame 9000
    for i in range(5, 9000, 5):
        f2 = fdf[fdf["frame"] == i]     # extract frame
        fdff = f2

        curr_coords = np.round(fdff[[' x', ' y']].values, 2)  # current frame coords
        
        # ensure previous frame exists and current is not empty
        if prev_coords is not None and len(curr_coords) > 0:
            
            # compute pairwise distances between previous and current coordinates
            distances = cdist(prev_coords, curr_coords)

            # minimum distance per previous point and associated index
            min_distances = np.min(distances, axis=1)
            min_indices = np.argmin(distances, axis=1)

            # detect non-unique mappings (collisions)
            unique_min_indices, counts = np.unique(min_indices, return_counts=True)
            non_unique_indices = unique_min_indices[counts > 1]
            
            # distances from ambiguous matches
            non_unique_min_distances = min_distances[np.isin(min_indices, non_unique_indices)]

            # indices to exclude due to ambiguous mapping
            exclude_indices = np.where(np.isin(min_distances, non_unique_min_distances))[0]
            
            # remaining usable indices
            all_indices = np.arange(len(min_distances))
            valid_indices = np.setdiff1d(all_indices, exclude_indices)

            # points moving above speed threshold and below max displacement
            moving_indices = valid_indices[np.where((min_distances[valid_indices] > speed_threshold) & 
                                                   (min_distances[valid_indices] < max_distance_threshold))]

            # compute speeds if at least 2 valid moving points exist
            if len(moving_indices) > 1:

                intd = []
                for i in moving_indices:
                    dy = curr_coords[min_indices[i],1] - prev_coords[i,1]
                    dx = curr_coords[min_indices[i],0] - prev_coords[i,0]
                    d = np.sqrt(dy**2 + dx**2)     # Euclidean distance
                    intd.append(d / 9.6)           # convert to speed per time step
                    
                intermediatespeeds.append(np.mean(intd))  # mean speed for this frame
        
        prev_coords = curr_coords  # update previous frame

    # prepare output DataFrame
    prefix = filename.split("\\")[-1].split("_")[0]
    result_df = pd.DataFrame({"Mean_Speed": intermediatespeeds})
    
    # save output CSV
    result_df.to_csv(output_folder, index=False)

# Main function to initiate multiprocessing
def main():
    for cond in con:
        if cond == "CEN":
            folder = folder_CEN
        elif cond == "DIS":
            folder = folder_DIS
        
        file_pattern = os.path.join(folder, "*.tsv")
        tsv_files = glob.glob(file_pattern)

        # run processing in parallel using 6 worker processes
        with multiprocessing.Pool(processes=6) as pool:
            pool.starmap(process_tsv_file, [(filename, cond, folder) for filename in tsv_files])

if __name__ == '__main__':
    main()
