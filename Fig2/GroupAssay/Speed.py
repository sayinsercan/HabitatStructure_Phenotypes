from scipy.spatial.distance import cdist
import numpy as np
import pandas as pd


# Initialize variables
filtered_cluster_sizes_list = []
total_locusts_list = []

cons = ["DIS","CEN"]
speeds = []
for count, c in enumerate(cons):
    # Define file paths
    if c == "CEN":
        filename = ""
    if c == "DIS":
        filename = ""

    # Reading the CSV file
    data = pd.read_csv(filename)
    fish_names = sorted(set([col.split('_')[1] for col in data.columns if col.startswith('X_') or col.startswith('Y_')]))
    data.replace([np.inf, -np.inf], np.nan, inplace=True)

    x_columns = [col for col in data.columns if col.startswith('X_')]
    y_columns = [col for col in data.columns if col.startswith('Y_')]


    # Calculate the midpoints for all fish X and Y in one go
    midpoints_x = (data[x_columns].min(axis=0) + data[x_columns].max(axis=0)) / 2
    midpoints_y = (data[y_columns].min(axis=0) + data[y_columns].max(axis=0)) / 2

    # Calculate nanmedian for the overall center
    centerX = np.nanmedian(midpoints_x)
    centerY = np.nanmedian(midpoints_y)
    
    data = data[::5]
    
    ds = []
    max_distance_threshold = 1.6
    speed_threshold = 0.08

    prev_coords = None
    for index, row in data.iterrows():
        curr_coords = []
        for i in fish_names:
            x,y = row[f'X_{i}']-centerX, row[f'Y_{i}']-centerY
            curr_coords.append([x,y])
        curr_coords = np.array(curr_coords)
        curr_coords = curr_coords[~np.isnan(curr_coords).any(axis=1)]
        # print(curr_coords)
        if prev_coords is not None:

            distances = cdist(prev_coords, curr_coords)

            # Find minimum distances and corresponding indices
            min_distances = np.min(distances, axis=1)
            min_indices = np.argmin(distances, axis=1)


            # Identify non-unique indices
            unique_min_indices, counts = np.unique(min_indices, return_counts=True)
            non_unique_indices = unique_min_indices[counts > 1]
            
            # Get the min_distances for non-unique min_indices
            non_unique_min_distances = min_distances[np.isin(min_indices, non_unique_indices)]

            # Find indices to exclude based on non-unique min_distances
            exclude_indices = np.where(np.isin(min_distances, non_unique_min_distances))[0]
            
            # Calculate moving_indices excluding the non-unique min_distances
            all_indices = np.arange(len(min_distances))
            valid_indices = np.setdiff1d(all_indices, exclude_indices)
            moving_indices = valid_indices[np.where((min_distances[valid_indices] > speed_threshold) & 
                                                   (min_distances[valid_indices] < max_distance_threshold))]

            if len(moving_indices) >0:
                intd=[]
                for i in moving_indices:
                    dy = curr_coords[min_indices[i],1] - prev_coords[i, 1]
                    dx = curr_coords[min_indices[i],0] - prev_coords[i,0]
                    d = np.sqrt(dy**2+dx**2)
                    intd.append(d*10/1.6)

                # Store the data for this pair
                speeds.append({
                    'mean speed': np.mean(intd),
                    'condition': c,
                    'trial': 0
                })
        prev_coords = curr_coords
df = pd.DataFrame(speeds)
df.to_csv('', index=False)
