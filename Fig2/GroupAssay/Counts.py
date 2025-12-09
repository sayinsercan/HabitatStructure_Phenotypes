import numpy as np
import pandas as pd

trialnum = 

# Initialize variables
filtered_cluster_sizes_list = []
total_locusts_list = []

cons = ["DIS","CEN"]
cs = []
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
 
    for index, row in data.iterrows():

        # print(index)
        curr_coords = []
        furr_coords = []
        for i in fish_names:
            x,y = row[f'X_{i}']-centerX, row[f'Y_{i}']-centerY
            distance = np.sqrt(x**2+y**2)
            # print(x,y)
            if distance <10:
                curr_coords.append([x,y])

        curr_coords = np.array(curr_coords)
        counts = 0
        for i in range(len(curr_coords)):
            for j in range(i+1, len(curr_coords)):  # Only check each pair once
                # Calculate distance
                dx = curr_coords[j][0] - curr_coords[i][0]
                dy = curr_coords[j][1] - curr_coords[i][1]
                distance = np.sqrt(dx**2 + dy**2)
        
                if distance <= 1.6/2:
                    counts += 1
        cs.append({
            'counts': counts,
            'condition': c,
            'trial': trialnum
        })

df = pd.DataFrame(cs)
df.to_csv('', index=False)
