import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import RegularPolygon
from matplotlib.collections import PatchCollection

# Define the size of the grid
grid_size = (10, 10)
hex_size = 1  # Size of each hexagon

# Create a hexagonal grid
x_offset = np.sqrt(3) * hex_size
y_offset = 1.5 * hex_size

hex_positions = []
for row in range(grid_size[0]):
    for col in range(grid_size[1]):
        x = col * x_offset + (row % 2) * (x_offset / 2)
        y = row * y_offset
        hex_positions.append((x, y))

# Define biomes
biomes = {
    'Forest': '#228B22',
    'Swamp': '#556B2F',
    'Desert': '#F4A460',
    'Mountain': '#8B4513',
    'Beach': '#F0E68C'
}

# Assign biomes to hexagons
np.random.seed(42)  # For reproducibility
biome_map = np.random.choice(list(biomes.keys()), size=len(hex_positions))

# Create a plot
fig, ax = plt.subplots(figsize=(12, 10))

# Draw hexagons
hexagons = []
for i, (x, y) in enumerate(hex_positions):
    hexagon = RegularPolygon((x, y), numVertices=6, radius=hex_size/np.sqrt(3),
                             orientation=np.pi/6, edgecolor='black', facecolor=biomes[biome_map[i]])
    hexagons.append(hexagon)

# Add the hexagons to the plot
hex_collection = PatchCollection(hexagons, match_original=True)
ax.add_collection(hex_collection)

# Set plot limits and aspect ratio
ax.set_xlim(0, grid_size[1] * x_offset)
ax.set_ylim(0, grid_size[0] * y_offset)
ax.set_aspect('equal', adjustable='box')

# Hide axes
ax.axis('off')

# Add bays and places of interest (for illustration)
bays = [(3, 15), (12, 7)]  # Example positions for bays
places_of_interest = [(7, 12), (10, 5), (5, 8)]  # Example positions for places of interest

# Plot bays and places of interest
for x, y in bays:
    ax.plot(x, y, 'bo', markersize=10)  # Blue circles for bays
for x, y in places_of_interest:
    ax.plot(x, y, 'ro', markersize=10)  # Red circles for places of interest

plt.title(\"Fantasy Island Map with Hexagonal Grid\")
plt.show()"
