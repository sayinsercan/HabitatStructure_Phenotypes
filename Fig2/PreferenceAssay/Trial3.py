import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from scipy.ndimage import gaussian_filter
import seaborn as sns
import os
from scipy.stats import mannwhitneyu


# Parameters
t = "trial3"
Con = ["Dis", "Cen"]  # Conditions to loop through
base_folder = " "
savefolder = " "
# colnames = ["coords", "x", "y", "likelihood"]

# Data container for each condition
all_data = {"Condition": [], "PI": [], "time": [], "activity": []}

# Loop through each condition
for condition in Con:
    folder = base_folder + condition
    files = [f for f in os.listdir(folder) if f.endswith('.csv')]
    
    # Accumulate data for current condition
    PI = []
    time = []
    activity = []

    for f in files:
        df = pd.read_csv(os.path.join(folder, f), header=0)

        df['x'] = df['X (cm)']
        df['y'] = df['Y (cm)']
        df['y'] *=1.2
        
        if condition == "Dis":
            # Rotate points by -42 degrees
            theta = np.radians(-85)
        if condition == "Cen":
            # Rotate points by -42 degrees
            theta = np.radians(98)
        rotation_matrix = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
        rotated_points = rotation_matrix @ np.vstack((df['x'], df['y']))
        df['x'] = rotated_points[0, :]
        df['y'] = rotated_points[1, :]
      
        # Calculate differences and distance
        dx = df['x'].diff()
        dy = df['y'].diff()
        distance = np.sqrt(dx**2 + dy**2)

        # Mask distances and apply the same mask to x and y
        mask = distance > 10
        distance = distance.mask(mask)
        df['x'] = df['x'].mask(mask)
        df['y'] = df['y'].mask(mask)

        summed_distance = distance.sum() / (3.6/15) / 900

        if condition == "Dis":
            circle1_center = (23.3, -5)
            circle2_center = (23.3, -19)
            radius = 3.6
        if condition == "Cen":
            circle1_center = (-23, 17)
            circle2_center = (-23, 5.5)
            radius = 3.6
            
        # Calculate distances to circle centers
        distances_to_circle1 = np.sqrt((df['x'] - circle1_center[0])**2 + (df['y'] - circle1_center[1])**2)
        distances_to_circle2 = np.sqrt((df['x'] - circle2_center[0])**2 + (df['y'] - circle2_center[1])**2)

        in_circle1_mask = distances_to_circle1 <= radius
        in_circle2_mask = distances_to_circle2 <= radius

        # Calculate PI index
        animal = in_circle1_mask.sum()
        empty = in_circle2_mask.sum()

        if animal + empty == 0:
            pi_index = 0
        else:
            pi_index = (animal - empty) / (animal + empty)#
        time_stim = animal / 300
        
        # Append PI index for this file and condition
        PI.append(pi_index)
        time.append(time_stim)
        activity.append(summed_distance)
    # Add data to all_data dictionary for current condition
    all_data["Condition"].extend([condition] * len(PI))
    all_data["PI"].extend(PI)
    all_data["time"].extend(time)
    all_data["activity"].extend(activity)
    
# Convert all_data to DataFrame for plotting
all_data_df = pd.DataFrame(all_data)
all_data_df.to_csv(" "+t+".csv", index=False)

