import csv
import math
import os

INPUT_FILE = os.path.expanduser('maps/boundary_map_clean_hull.csv')
OUTPUT_FILE = os.path.expanduser('maps/boundary_map_interpolated.csv')

STEP = 0.3  # meters between points (VERY IMPORTANT)

points = []

with open(INPUT_FILE, 'r') as f:
    reader = csv.reader(f)
    next(reader)
    for row in reader:
        points.append((float(row[0]), float(row[1])))

interpolated = []

for i in range(len(points)):
    x1, y1 = points[i]
    x2, y2 = points[(i + 1) % len(points)]  # close the loop

    dx = x2 - x1
    dy = y2 - y1
    dist = math.hypot(dx, dy)

    n = max(1, int(dist / STEP))

    for j in range(n):
        t = j / n
        xi = x1 + t * dx
        yi = y1 + t * dy
        interpolated.append((xi, yi))

# Save
with open(OUTPUT_FILE, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['x', 'y'])
    for p in interpolated:
        writer.writerow(p)

print(f"Interpolated boundary saved to {OUTPUT_FILE}")
print(f"Points: {len(interpolated)}")
