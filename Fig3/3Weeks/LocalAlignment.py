import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
import glob
from scipy.spatial.distance import cdist
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap

plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 1.5,
    'font.family': 'Arial',
    'font.size': 8
})

# Define the two colors
start_color = "#00e6e6"
end_color = "#ff0066"

# Create a custom colormap from the two colors
custom_cmap = LinearSegmentedColormap.from_list("custom_palette", [start_color, end_color])
# Generate a palette with 21 interpolated colors
num_colors = 22
palette = [custom_cmap(i / (num_colors - 1)) for i in range(num_colors)]


con = ["DIS","CEN"]
interaction_data = []
# Initialize a list to store all cluster sizes
g = []
fractions = []
for c in con:
    f=[]
    if c == "CEN":
        directory = r''
        csv_files = glob.glob(os.path.join(directory, "*.csv"))
    if c == "DIS":
        directory = r''
        csv_files = glob.glob(os.path.join(directory, "*.csv"))
    for idx, csv_file in enumerate(csv_files):
        
        header_row = pd.read_csv(csv_file, nrows=0).columns.tolist()
        fish_names = sorted(set(col.split('_')[1] for col in header_row if col.startswith('X_fish')))    
        
        if c == "CEN":
            patchX = [16.24, 16.20, 16.16, 15.96, 15.76, 15.84, 158.4, 15.84, 15.80, 15.71, 
                      16.12, 16.20, 16.04, 16.00, 15.67, 15.71, 14.91, 14.83, 16.00, 15.84, 
                      16.16, 16.24]
            
            patchY = [14.49, 14.57, 14.53, 14.57, 14.61, 14.53, 14.69, 14.61, 14.53, 14.53, 
                      14.41, 14.45, 14.98, 14.90, 14.86, 14.65, 14.45, 14.53, 14.25, 14.23, 
                      14.49, 14.41]
            patchR = 3
        if c == "DIS":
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
        
        # ds = []
        max_distance_threshold = 1.6
        speed_threshold = 0.08
    
        patchX[idx] -= centerX
        patchY[idx] -= centerY

        
        if idx == 1:
            if c == "CEN":
                data[x_columns] -= 2.5
            if c == "DIS":
                data[x_columns] += 1.0
                data[y_columns] += 2

        if idx == 14:
            if c == "CEN":
                data[x_columns] -= 2.5    

        a = []
        for index, row in data[:-5].iterrows():
            p = []
            curr_coords = []
            furr_coords = []
            for i in fish_names:
                x,y = row[f'X_{i}']-centerX, row[f'Y_{i}']-centerY
                distance = np.sqrt(x**2+y**2)
                if distance <10:
                    distancetoPatch = np.sqrt((x-patchX[idx])**2 + (y-patchY[idx])**2)
                    if c == "CEN":
                        if distancetoPatch > patchR:
                            curr_coords.append([x,y])
                    if c == "DIS":
                        if np.all(distancetoPatch > patchR): 
                            curr_coords.append([x,y])
        
                future_x = data.loc[index + 5, f'X_{i}'] - centerX
                future_y = data.loc[index + 5, f'Y_{i}'] - centerY
                distance = np.sqrt(future_x**2+future_y**2)
                # print(x,y)
                if distance <10:
                    distancetoPatch = np.sqrt((x-patchX[idx])**2 + (y-patchY[idx])**2)
                    if c == "CEN":
                        if distancetoPatch > patchR:
                            furr_coords.append([future_x, future_y])
                    if c == "DIS":
                        if np.all(distancetoPatch > patchR):  
                            furr_coords.append([future_x, future_y])
            curr_coords = np.array(curr_coords)
            furr_coords = np.array(furr_coords)
            if furr_coords.size>0 and curr_coords.size>0:
                distances = cdist(curr_coords, furr_coords)
    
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
 
                coords = []                
                if len(moving_indices) >1:
                    coords = []
                    headings = []
                    for i in moving_indices:
                        coords.append([curr_coords[i, 0], curr_coords[i, 1]])
                        # Calculate heading
                        delta_x = furr_coords[min_indices[i],0] - curr_coords[i, 0]
                        delta_y = furr_coords[min_indices[i],1] - curr_coords[i, 1]
                        heading = np.arctan2(delta_y, delta_x)
                        headings.append([np.cos(heading), np.sin(heading)])  # Store heading as a unit vector
                        
                    coords = np.array(coords)        # current positions of moving fish
                    headings = np.array(headings)    # heading unit vectors for those fish
                    
                    # Distance matrix between all fish
                    dist_matrix = cdist(coords, coords)
                    
                    # Replace self-distances with a big number so they won't be chosen
                    np.fill_diagonal(dist_matrix, np.inf)
                    
                    for i in range(len(coords)):
                        # Find closest neighbor j for fish i
                        j = np.argmin(dist_matrix[i])
                        distance = dist_matrix[i, j]
                    
                        if distance <= 1.6*2:  # apply your thresholds
                            # Dot product between heading vectors of fish i and its nearest neighbor j
                            cosine_distance = np.dot(headings[i], headings[j])
                    
                            interaction_data.append({
                                'index1': i,
                                'index2': j,
                                'dx': (coords[j][0] - coords[i][0]) / 0.16,
                                'dy': (coords[j][1] - coords[i][1]) / 0.16,
                                'cosine_distance': cosine_distance,
                                'euc_distance': distance / 0.16,
                                'day': idx,
                                'condition': c
                            })                

df = pd.DataFrame(interaction_data)
# df.to_csv(r'E:\Maddy\Trial2\40min\Output_9am\interaction_data_closestneighbor.csv', index=False)
# df = pd.read_csv(r'')

for condition, subset in df.groupby("condition"):
    fig, ax = plt.subplots(figsize=(0.8, 0.9), dpi=300)

    # Use the full subset (all days combined)
    h = ax.hist2d(
        subset["euc_distance"],
        subset["cosine_distance"],
        bins=10,
        cmap="magma",
        range=[[0, 20], [-1, 1]],
        vmax=13000,
        vmin=0,
        rasterized=True
    )

    # Add colorbar
    cbar = plt.colorbar(h[3], ax=ax)
    cbar.set_label("Counts")

    plt.ylabel("Cosine Dist")
    plt.xlabel("Euclidean Dist")
    plt.savefig(f"")
    plt.show()
    
    
    
threshold = 0.8
summary = (
    df.groupby(["condition", "day"])
      .apply(lambda g: (g["cosine_distance"] > threshold).mean())  # fraction
      .reset_index(name="fraction_above_0.8")
)

paltt=["#009999", "#66004d"]
# Plot lineplot
fig, ax = plt.subplots(figsize=(1.6, 0.9), dpi=300)
sns.lineplot(
    data=summary,
    x="day",
    y="fraction_above_0.8",
    hue="condition",
    palette=paltt,
    hue_order=["DIS", "CEN"]
)
plt.xticks([0,21],["Day 1","Day 23"])#,rotation=90)
plt.xlabel("Day")
plt.ylabel("Frac [Cos Dist > 0.8]")
plt.ylim(0.1, 0.4)   # since it's a fraction
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.savefig(r"")
plt.show()


for condition, subset in df.groupby("condition"):
    fig, ax = plt.subplots(figsize=(1.6, 0.9), dpi=300)
    
    days = sorted(subset["day"].unique())
    
    for i, day in enumerate(days):
        day_subset = subset[subset["day"] == day]
        color = palette[i % len(palette)]
        sns.kdeplot(
            data=day_subset, 
            x="cosine_distance", 
            color=color, 
            cut=0,
        )
    
    plt.xlabel("Cosine Distance")
    plt.ylabel("Density")
    plt.ylim(0,1.5)
    plt.legend().set_visible(False)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    # ax.spines['bottom'].set_visible(False)
    # plt.savefig(f"E:/Maddy/Figures/3weeks_{con}_pdf.svg")
    plt.show()
    
for condition, subset in df.groupby("condition"):
    fig, ax = plt.subplots(figsize=(0.8, 0.9), dpi=300)

    days = sorted(subset["day"].unique())

    for i, day in enumerate(days):
        day_subset = subset[subset["day"] == day]
        
        h = ax.hist2d(
            day_subset["euc_distance"],
            day_subset["cosine_distance"],
            bins=10,
            cmap="magma",  # or "magma", "plasma", et
            # density=True,
            # vmax=250,
            range=[[0,20],[-1,1]],
            rasterized=True
        )
    cbar = plt.colorbar(h[3], ax=ax)
    cbar.set_label("Counts")

    plt.ylabel("Cosine Dist")
    plt.xlabel("")
    plt.title(condition)
    # plt.savefig(f"E:/Maddy/Figures/3weeks_9am_cosineHIST2D_{condition}.svg")
    plt.show()    
        
