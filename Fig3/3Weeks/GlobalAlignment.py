import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
import glob
from scipy.spatial.distance import cdist
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap

start_color = "#00e6e6"
end_color = "#ff0066"
# Create a custom colormap from the two colors
custom_cmap = LinearSegmentedColormap.from_list("custom_palette", [start_color, end_color])
# Generate a palette with 21 interpolated colors
num_colors = 22
palette = [custom_cmap(i / (num_colors - 1)) for i in range(num_colors)]

plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 1.5,
    'font.family': 'Arial',
    'font.size': 8
})

conditions = ["DIS","CEN"]

# Initialize a list to store all cluster sizes
aligns = []
interaction_data = []

for con in conditions:

    if con == "CEN":
        directory = r''
        csv_files = glob.glob(os.path.join(directory, "*.csv"))
    if con == "DIS":
        directory = r''
        csv_files = glob.glob(os.path.join(directory, "*.csv"))
    csv_files = csv_files[:22]
    for idx, csv_file in enumerate(csv_files):
        # print(csv_file)
        header_row = pd.read_csv(csv_file, nrows=0).columns.tolist()
        fish_names = sorted(set(col.split('_')[1] for col in header_row if col.startswith('X_fish')))    
        
        
        if con == "CEN":
            patchX = [16.24, 16.20, 16.16, 15.96, 15.76, 15.84, 158.4, 15.84, 15.80, 15.71, 
                      16.12, 16.20, 16.04, 16.00, 15.67, 15.71, 14.91, 14.83, 16.00, 15.84, 
                      16.16, 16.24]
            
            patchY = [14.49, 14.57, 14.53, 14.57, 14.61, 14.53, 14.69, 14.61, 14.53, 14.53, 
                      14.41, 14.45, 14.98, 14.90, 14.86, 14.65, 14.45, 14.53, 14.25, 14.23, 
                      14.49, 14.41]
            patchR = 3
        if con == "DIS":
            patchX = [
             [1757,1084,778,681,895,1334,1854,2289,2446,2204,1717,1362,1088,1322,1849,1974,1628],
             [1757,1084,770,681,891,1330,1862,2281,2450,2236,1721,1366,1084,1310,1878,1974,1632],
             [1749,1080,754,685,891,1338,1858,2269,2438,2220,1708,1378,1072,1289,1858,1958,1628],
             [1745,1088,758,669,874,1342,1849,2285,2438,2224,1717,1374,1088,1322,1845,1962,1652],
             [1753,1084,770,661,899,1346,1866,2289,2438,2216,1713,1362,1104,1318,1878,1966,1632],
             [1753,1076,778,677,899,1334,1862,2269,2434,2212,1708,1374,1112,1338,1866,1966,1652],
             [1745,1092,766,685,895,1342,1854,2277,2442,2180,1700,1378,1092,1314,1849,1978,1636],
             [1753,1084,762,653,870,1330,1854,2260,2434,2168,1696,1366,1092,1322,1845,1978,1628],
             [1757,1080,766,673,891,1342,1854,2264,2442,2212,1713,1366,1136,1338,1841,1974,1640],
             [1741,1096,742,677,887,1330,1866,2301,2442,2204,1717,1382,1124,1318,1849,1970,1644],
             [1749,1072,750,665,878,1334,1878,2297,2434,2236,1725,1374,1128,1322,1849,1958,1628],
             [1745,1076,754,681,899,1346,1854,2309,1558,2220,1721,1350,1128,1336,1890,1970,1574],
             [1753,1080,1981,689,907,1334,1858,2305,2446,2204,1717,1334,1136,1354,1866,1970,1648],
             [1777,1080,733,641,891,1334,1858,2305,2438,2240,2106,1358,1084,1314,1845,1970,1604],
             [1797,1096,762,673,895,1322,1854,2305,2430,2212,1692,1326,1088,1293,1845,1986,1624],
             [1781,1084,754,685,895,1334,700,2289,2397,2146,1704,1338,1108,1293,1862,1978,1632],
             [1789,1068,762,685,911,1342,1833,2325,2389,2216,1704,1358,1112,1269,1890,1962,1632],
             [1781,1080,725,605,939,1330,1858,2313,2393,2196,1688,1370,1060,1330,1882,1966,1644],
             [1717,1112,754,685,911,1298,1813,2341,2406,2172,1684,1362,1052,1273,1817,2011,1580],
             [1737,2184,2410,2264,1821,1322,883,669,742,1120,1680,1370,1036,1277,1829,1982,1559],
             [1777,1072,782,685,943,1394,1833,2260,2490,2220,1737,1382,1028,1293,1841,2035,1608],
             [1765,1108,790,689,947,1378,1845,2248,2462,2236,1733,1366,1036,1338,1866,2047,1612]
            ]
            
            patchY = [
             [2537,2388,1977,1494,942,676,700,930,1534,2086,2166,1921,1731,1341,1111,1711,1558],
             [2549,2388,1973,1498,950,668,692,934,1530,2090,2154,1913,1707,1328,1123,1707,1542],
             [2545,2392,1973,1482,938,684,696,921,1530,2090,2150,1921,1707,1332,1123,1739,1566],
             [2541,2388,2005,1478,934,680,692,930,1538,2090,2162,1921,1691,1357,1119,1739,1562],
             [2541,2384,2001,1465,950,680,684,934,1550,2086,2150,1909,1691,1345,1123,1723,1570],
             [2553,2404,2013,1469,946,684,704,926,1546,2086,2150,1913,1715,1349,1131,1751,1570],
             [2553,2392,1997,1473,934,680,696,938,1538,2086,2175,1913,1699,1345,1135,1711,1562],
             [2549,2408,2013,1506,934,688,700,926,1558,2078,2171,1913,1695,1349,1119,1739,1554],
             [2553,2412,2001,1490,950,696,708,926,1550,2086,2158,1909,1683,1320,1123,1719,1558],
             [2541,2392,1989,1502,934,668,692,913,1542,2086,2175,1925,1687,1349,1115,1719,1566],
             [2545,2396,1989,1457,950,696,700,938,1558,2090,2162,1937,1683,1336,1115,1735,1574],
             [2541,2396,2029,1506,942,664,700,821,1522,2154,2158,1925,1687,1361,1095,1756,1578],
             [2541,2384,1981,1498,938,688,700,821,1526,2130,2106,1905,1699,1341,1111,1731,1570],
             [2549,2372,1981,1498,930,664,700,817,1554,2142,2094,1905,1663,1308,1127,1687,1562],
             [2545,2388,2005,1469,946,680,700,809,1502,2146,2078,1909,1683,1324,1139,1699,1534],
             [2549,2392,2005,1510,962,672,700,809,1457,2074,2166,1921,1711,1332,1127,1735,1538],
             [2525,2380,2005,1453,934,680,688,821,1465,2150,2187,1941,1699,1324,1171,1739,1530],
             [2517,2408,2042,1514,942,664,688,821,1465,2146,2162,1973,1643,1336,1127,1707,1550],
             [2553,2376,2086,1514,913,660,631,905,1598,2162,2175,1989,1683,1300,1091,1719,1530],
             [2557,2150,1598,917,648,648,893,1514,2058,2400,2179,1993,1711,1312,1083,1719,1522],
             [2525,2356,2005,1514,938,688,704,893,1526,2142,2126,1933,1703,1288,1091,1768,1550],
             [2497,2316,2001,1490,942,668,704,889,1522,2154,2118,1941,1687,1304,1063,1751,1542]
            ]
        


    
            patchX = [[item / 100 for item in sublist] for sublist in patchX]
            patchY = [[item / 100 for item in sublist] for sublist in patchY]
            patchR = 1.32
        
            patchX = np.array(patchX)
            patchY = np.array(patchY)
        
        # Reading the CSV file
        data = pd.read_csv(csv_file)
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
    
        patchX[idx] -= centerX
        patchY[idx] -= centerY
        
                
        if idx == 1:
            if con == "CEN":
                data[x_columns] -= 2.5
            if con == "DIS":
                data[x_columns] += 1.0
                data[y_columns] += 2

        if idx == 14:
            if con == "CEN":
                data[x_columns] -= 2.5   
     
        prev_coords = np.array([])
        for index, row in data.iterrows():
            curr_coords = []
            for i in fish_names:
                x,y = row[f'X_{i}']-centerX, row[f'Y_{i}']-centerY
                distance = np.sqrt(x**2+y**2)
                distancetoPatch = np.sqrt((x-patchX[idx])**2 + (y-patchY[idx])**2)
                if con == "CEN":
                    if distance < 10 and distancetoPatch > patchR:
                        curr_coords.append([x,y])
                if con == "DIS":
                    if distance < 10 and np.all(distancetoPatch > patchR):
                        curr_coords.append([x,y])
            curr_coords = np.array(curr_coords)
            if prev_coords.size>0 and curr_coords.size>0:
                # fig, ax = plt.subplots()
                # plt.scatter(prev_coords[:, 0],prev_coords[:, 1],color="blue")
                # plt.scatter(curr_coords[:, 0],curr_coords[:, 1],color="green")   
                # if con == "DIS":
                #     for p in range(len(patchX[idx])):
                #         circle = Circle((patchX[idx][p], patchY[idx][p]), patchR, edgecolor='red', facecolor='none')
                #         ax.add_patch(circle)
                # if con == "CEN":
                #     circle = Circle((patchX[idx], patchY[idx]), patchR, edgecolor='red', facecolor='none')
                #     ax.add_patch(circle)
                # plt.ylim(-12,12)
                # plt.xlim(-12,12)
                # # plt.axis("equal")
                # plt.show()    
            
                # if len(prev_coords) == len(curr_coords):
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
    
                if len(moving_indices) >1:
                    chi = []
    
                    for i in moving_indices:
    
                        theta = np.arctan2(prev_coords[i,1], prev_coords[i,0])
                        alpha = np.arctan2(curr_coords[min_indices[i],1] - prev_coords[i, 1], curr_coords[min_indices[i],0] - prev_coords[i, 0])
                        chi.append(np.arcsin(np.sin(theta - alpha)))
                        # print(chi)
                        # if len(chi)>1:
                    phi = (2 / len(chi)) * np.sum(chi) / np.pi
                    interaction_data.append({
                        'phi': np.abs(phi),
                        'day': idx,
                        'condition': con
                    }) 
            prev_coords = curr_coords
 

df = pd.DataFrame(interaction_data)
df.to_csv(r'', index=False)  

conditions = df['condition'].unique()

# Loop over each condition and save a separate plot
for idx, con in enumerate(conditions):
    df_con = df[df['condition'] == con]
    fig, ax = plt.subplots(figsize=(0.7, 0.9), dpi=300)
    # Loop over days within this condition
    for j, day in enumerate(sorted(df_con['day'].unique())):
        ds = df_con[df_con['day'] == day]['phi']
        sns.kdeplot(ds, cut=0, ax=ax, label=f"Day {day}",color=palette[j])
    ax.set_ylabel("Prob Density")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["D1", "D23"])  # <- you can change to numeric if needed
    ax.set_ylim(0, 5)
    ax.set_yticks([0, 5])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.savefig(fr"")
    plt.show()

threshold = 0.5
summary = (
    df.groupby(["condition", "day"])
      .apply(lambda g: (g["phi"] > threshold).mean())  # fraction
      .reset_index(name="fraction_above_0.5")
)
plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 1.5,
    'font.family': 'Arial',
    'font.size': 8
})
paltt=["#009999", "#66004d"]
# Plot lineplot
fig, ax = plt.subplots(figsize=(1.6, 0.9), dpi=300)
sns.lineplot(
    data=summary,
    x="day",
    y="fraction_above_0.5",
    hue="condition",
    palette=paltt,
    hue_order=["DIS", "CEN"]
)
plt.xticks([0,21],["Day 1","Day 23"])#,rotation=90)
# plt.xlabel("Day")
plt.ylabel("Frac [Align > 0.8]")
plt.ylim(0.0, 0.5)   # since it's a fraction
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.savefig(r"")
plt.show()
