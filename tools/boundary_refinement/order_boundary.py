import csv
import math

INPUT = "maps/boundary_map_final.csv"
OUTPUT = "maps/boundary_map_ordered.csv"

points = []
with open(INPUT) as f:
    r = csv.reader(f)
    next(r)
    for row in r:
        points.append((float(row[0]), float(row[1])))

# --- centroid ---
cx = sum(p[0] for p in points) / len(points)
cy = sum(p[1] for p in points) / len(points)

# --- sort by angle ---
def angle(p):
    return math.atan2(p[1] - cy, p[0] - cx)

points_sorted = sorted(points, key=angle)

# --- close the loop ---
points_sorted.append(points_sorted[0])

# --- save ---
with open(OUTPUT, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['x', 'y'])
    for p in points_sorted:
        w.writerow(p)

print("Ordered boundary saved:", OUTPUT)

