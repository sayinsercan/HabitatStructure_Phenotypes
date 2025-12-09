# -*- coding: utf-8 -*-
"""
Created on Wed Oct 30 13:00:30 2024

@author: Sercan
"""

# -*- coding: utf-8 -*-
"""
Created on Wed Oct 30 12:59:29 2024

@author: Sercan
"""

# -*- coding: utf-8 -*-
"""
Created on Wed Oct 30 12:28:36 2024

@author: Sercan
"""

# -*- coding: utf-8 -*-
"""
Created on Wed Oct 30 10:42:07 2024

@author: Sercan
"""

# -*- coding: utf-8 -*-
"""
Created on Wed Sep  4 15:26:14 2024
@author: Sercan
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from scipy.ndimage import gaussian_filter
import seaborn as sns
import os

#90 = 4.5 cm

# Parameters
t = "ctrl"
# Con = ["Dis", "Cen"]  # Conditions to loop through
# Con = ["Cen"]  # Conditions to loop through
Con = ["Dis","Cen"] 
base_folder = "E:/Maddy/PI/Data/Trial_OctCtrl/"
savefolder = "E:/Maddy/PI/Output"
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
    for idx, f in enumerate(files):
        print(f"Processing file: {f} under condition: {condition}")
        
        # Read the CSV file
        df = pd.read_csv(os.path.join(folder, f), header=0)


        df['x'] = df['X (cm)']
        df['y'] = df['Y (cm)']
        
        if condition == "Dis":
            df['x'] *=1.0
            theta = np.radians(2)
        if condition == "Cen":
            df['x'] *=1.1
            theta = np.radians(-43)
            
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
        if condition == "Dis":
            circle1_center = (16, 13.5)
            circle2_center = (16, 6.85)
            radius = 1.5

        if condition == "Cen":
            circle1_center = (22, 8)
            circle2_center = (22, -10)
            radius = 4.2
        
        summed_distance = distance.sum() / (radius/15) / 900
        # plt.plot(df['x'],df['y'])

# if condition == "Dis":
#     plt.xlim(10,30)
#     plt.ylim(0,20)
#     # plt.plot([16,16],[5,15.5],zorder=3,color='k')#27n
#     # plt.plot([10.5,20.5],[10,10],zorder=3, color='k')#28
#     plt.gca().set_aspect('equal')
#     plt.title(idx)
#     circle1 = Circle((16, 13.5), radius, edgecolor='k', fill=False, zorder=2)
#     circle2 = Circle((16, 6.85),radius, edgecolor='k', fill=False, zorder=2)
#     plt.gca().add_patch(circle1)  
#     plt.gca().add_patch(circle2)
    
#     plt.show()


# if condition == "Cen":
#     plt.xlim(-10,50)
#     plt.ylim(-30,30)
#     # plt.plot([9,36],[0,0],zorder=3,color='k')#27n
#     # plt.plot([22,22],[-15,13],zorder=3, color='k')#28
#     plt.gca().set_aspect('equal')
#     plt.title(idx)
#     circle1 = Circle((22, 8), radius, edgecolor='k', fill=False, zorder=2)
#     circle2 = Circle((22, -10),radius, edgecolor='k', fill=False, zorder=2)
#     plt.gca().add_patch(circle1)  
#     plt.gca().add_patch(circle2)
    
#     plt.show()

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
            pi_index = (animal - empty) / (animal + empty)
            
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


all_data_df.to_csv("E:/Maddy/PI/Output/"+t+".csv", index=False)

# Plotting
fig, ax = plt.subplots(figsize=(0.8, 1.1), dpi=300)
plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 2,
    'font.family': 'Arial',
    'font.size': 8
})
# sns.violinplot(x="Condition", y="PI", data=all_data_df, cut=0, inner=None,palette=["#0800f7", "#f60008"])
sns.violinplot(x="Condition", y="PI", data=all_data_df, cut=0,palette=["grey", "black"],inner=None)
plt.ylabel("PI Index")
plt.xticks([])
plt.xlabel("")
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
# ax.spines['left'].set_visible(True)
ax.spines['bottom'].set_visible(False)
plt.ylim(-1,1)
plt.savefig("E:/Maddy/Figures/PreferenceIndex_control_PI.svg")
plt.show()

# Plotting
fig, ax = plt.subplots(figsize=(0.8, 1.1), dpi=300)
plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 2,
    'font.family': 'Arial',
    'font.size': 8
})
# sns.violinplot(x="Condition", y="PI", data=all_data_df, cut=0, inner=None,palette=["#0800f7", "#f60008"])
sns.violinplot(x="Condition", y="time", data=all_data_df, cut=0,palette=["grey", "black"],inner=None)
plt.ylabel("Time in Stim [min]")
plt.xticks([])
plt.xlabel("")
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
# ax.spines['left'].set_visible(True)
ax.spines['bottom'].set_visible(False)
plt.ylim(0,15)
plt.savefig("E:/Maddy/Figures/PreferenceIndex_control_Time.svg")
plt.show()

# Plotting
fig, ax = plt.subplots(figsize=(0.8, 1.1), dpi=300)
plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 2,
    'font.family': 'Arial',
    'font.size': 8
})
sns.violinplot(x="Condition", y="activity", data=all_data_df, cut=0,palette=["grey", "black"],inner=None)
plt.ylabel("Mean Speed [cm/s]")
plt.xticks([])
plt.xlabel("")
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False) 
# ax.spines['left'].set_visible(True)
ax.spines['bottom'].set_visible(False)
plt.yticks([0,4,8])
plt.ylim(0,8)
plt.savefig("E:/Maddy/Figures/PreferenceIndex_control_Activity.svg")
plt.show()

# # Assuming your dataframe 'all_data_df' has columns 'PI' (Preference Index) and 'Condition'
# group1 = all_data_df[all_data_df['Condition'] == 'Dis']['activity']
# group2 = all_data_df[all_data_df['Condition'] == 'Cen']['activity']
# stat, p_value = mannwhitneyu(group1, group2)
# print(f"Mann-Whitney U test: U={stat}, p={p_value}")    