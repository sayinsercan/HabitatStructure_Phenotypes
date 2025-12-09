import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter

t = "trial2"
Con = "Dis" #Cen

# Load and preprocess data
df = pd.read_csv(f" .csv")
df.replace([np.inf, -np.inf], np.nan, inplace=True)
df.dropna(inplace=True)

# # Centering data
extended_x, extended_y = df['x'], df['y']
extended_x -= 650
extended_y -= 550

dx, dy = extended_x.max() - extended_x.min(), extended_y.max() - extended_y.min()
extended_y *= dx / dy


# Rotate points by -42 degrees
theta = np.radians(-40)
rotation_matrix = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
rotated_points = rotation_matrix @ np.vstack((extended_x, extended_y))
extended_x, extended_y = rotated_points[0, :], rotated_points[1, :]

# Plotting smoothed histogram
hist, xedges, yedges = np.histogram2d(extended_x, extended_y, bins=[100, 100], density=True, range=[[-600,600],[-600,600]])
smoothed_hist = gaussian_filter(hist, sigma=2)

# Configuring plot appearance
fig, ax = plt.subplots(figsize=(1.5, 1.5), dpi=300)
plt.rcParams.update({
    'ytick.major.width': 2,
    'xtick.major.width': 2,
    'axes.linewidth': 2,
    'font.family': 'Arial',
    'font.size': 8
})
ax.spines['top'].set_visible(True)
ax.spines['right'].set_visible(True)
ax.spines['left'].set_visible(True)
ax.spines['bottom'].set_visible(True)

# Using pcolormesh for density plot
c = plt.pcolormesh(xedges, yedges, smoothed_hist.T, cmap='magma', rasterized=True)
plt.gca().set_aspect('equal')
plt.yticks([])
plt.xticks([])

plt.savefig(" ")
plt.show()

