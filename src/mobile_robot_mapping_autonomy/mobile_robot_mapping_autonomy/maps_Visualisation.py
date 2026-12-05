import csv
import matplotlib.pyplot as plt
import os

# -------- Paths --------
raw_file = os.path.expanduser('maps/boundary_map.csv')
clean_file = os.path.expanduser('maps/boundary_map_clean_hull.csv')

# -------- Read RAW data --------
x_raw, y_raw = [], []
with open(raw_file, 'r') as f:
    reader = csv.reader(f)
    next(reader)  # skip header
    for row in reader:
        x_raw.append(float(row[0]))
        y_raw.append(float(row[1]))

# -------- Read CLEANED data --------
x_clean, y_clean = [], []
with open(clean_file, 'r') as f:
    reader = csv.reader(f)
    next(reader)  # skip header
    for row in reader:
        x_clean.append(float(row[0]))
        y_clean.append(float(row[1]))

# -------- Plot --------
plt.figure(figsize=(12, 5))

# Raw boundary
plt.subplot(1, 2, 1)
plt.plot(x_raw, y_raw, '.-', markersize=3)
plt.title('Raw Boundary (Manual Mapping)')
plt.xlabel('x [m]')
plt.ylabel('y [m]')
plt.axis('equal')
plt.grid(True)

# Cleaned boundary
plt.subplot(1, 2, 2)
plt.plot(x_clean, y_clean, 'o-', linewidth=2)
plt.title('Cleaned Boundary (Post-Processing)')
plt.xlabel('x [m]')
plt.ylabel('y [m]')
plt.axis('equal')
plt.grid(True)

plt.tight_layout()
plt.show()
