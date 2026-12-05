import csv
import os

INPUT_FILE = os.path.expanduser('maps/boundary_map_interpolated.csv')
OUTPUT_FILE = os.path.expanduser('maps/boundary_map_patrol.csv')

WINDOW = 5  # smoothing window (odd number)

points = []

with open(INPUT_FILE, 'r') as f:
    reader = csv.reader(f)
    next(reader)
    for row in reader:
        points.append((float(row[0]), float(row[1])))

smoothed = []

half = WINDOW // 2
N = len(points)

for i in range(N):
    xs, ys = 0.0, 0.0
    for j in range(-half, half + 1):
        idx = (i + j) % N
        xs += points[idx][0]
        ys += points[idx][1]
    smoothed.append((xs / WINDOW, ys / WINDOW))

with open(OUTPUT_FILE, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['x', 'y'])
    for p in smoothed:
        writer.writerow(p)

print(f"Smoothed patrol path saved to {OUTPUT_FILE}")
