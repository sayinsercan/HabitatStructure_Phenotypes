import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Plotting setup
plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 2,
    'font.family': 'Arial',
    'font.size': 8
})
paltt=["#009999", "#66004d"]

# Initialize variables
filtered_cluster_sizes_list = []
total_locusts_list = []

cons = ["DIS","CEN"]

for count, c in enumerate(cons):
    # Define file paths
    if c == "CEN":
        filename = ""  # filename for CEN condition
    if c == "DIS":
        filename = ""  # filename for DIS condition

    # Reading the CSV file
    data = pd.read_csv(filename)  # load raw tracking data
    fish_names = sorted(set([col.split('_')[1] for col in data.columns if col.startswith('X_') or col.startswith('Y_')]))  # extract IDs
    data.replace([np.inf, -np.inf], np.nan, inplace=True)  # clean infinities

    x_columns = [col for col in data.columns if col.startswith('X_')]  # all X-position columns
    y_columns = [col for col in data.columns if col.startswith('Y_')]  # all Y-position columns

    # Calculate the midpoints for all fish X and Y in one go
    midpoints_x = (data[x_columns].min(axis=0) + data[x_columns].max(axis=0)) / 2  # midpoint of each column in X
    midpoints_y = (data[y_columns].min(axis=0) + data[y_columns].max(axis=0)) / 2  # midpoint of each column in Y

    # Calculate nanmedian for the overall center
    centerX = np.nanmedian(midpoints_x)  # global center X
    centerY = np.nanmedian(midpoints_y)  # global center Y
    data = data[::5]  # downsample for speed
    
    max_distance_threshold = 1.6  # pairwise distance cutoff
    speed_threshold = 0.08  # unused threshold, but retained

    dxs, dys = [], []  # store pairwise vector differences
    for index, row in data.iterrows():

        # print(index)
        curr_coords = []  # coordinates within radius
        furr_coords = []  # unused but retained

        for i in fish_names:
            x, y = row[f'X_{i}'] - centerX, row[f'Y_{i}'] - centerY  # center-relative coords
            distance = np.sqrt(x**2 + y**2)
            # print(x,y)
            if distance < 10:  # include only individuals close to center
                curr_coords.append([x, y])

        curr_coords = np.array(curr_coords)

        # compute pairwise offsets only once per unique pair
        for i in range(len(curr_coords)):
            for j in range(i+1, len(curr_coords)):  
                # Calculate distance
                dx = curr_coords[j][0] - curr_coords[i][0]
                dy = curr_coords[j][1] - curr_coords[i][1]
                distance = np.sqrt(dx**2 + dy**2)
        
                if distance <= 1.6:  # within interaction radius
                    dxs.append(dx)
                    dys.append(dy)

    # Plot 2D histogram of pairwise offsets
    fig, ax = plt.subplots(figsize=(1.1,1.1), dpi=300)
    plt.rcParams['ytick.major.width'] = 2
    plt.rcParams['xtick.major.width'] = 2
    plt.rcParams['axes.linewidth'] = 2
    plt.rcParams['font.family'] = 'Arial'
    plt.rcParams.update({'font.size': 8})

    # enforce visible spines
    ax.spines['top'].set_visible(True)
    ax.spines['right'].set_visible(True)
    ax.spines['left'].set_visible(True)
    ax.spines['bottom'].set_visible(True)

    # 2D histogram of dx/dy values
    h = ax.hist2d(dxs, dys, bins=[10, 10], cmap='magma', vmax=1600, rasterized=True)

    # axis formatting
    plt.yticks([-1.6,0,1.6],["-10","0","10"])  # rescaled labels
    plt.xticks([-1.6,0,1.6],["-10","0","10"])
    plt.gca().set_aspect('equal')

    # save output
    plt.savefig(f"")  # output filename to be filled
    plt.show()
