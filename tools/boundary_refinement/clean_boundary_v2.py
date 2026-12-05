import csv
import math

INPUT = "maps/boundary_map_clean.csv"
OUTPUT = "maps/boundary_map_final.csv"

# ---------- load points ----------
points = []
with open(INPUT) as f:
    reader = csv.reader(f)
    next(reader)
    for r in reader:
        points.append((float(r[0]), float(r[1])))

# ---------- centroid ----------
cx = sum(p[0] for p in points) / len(points)
cy = sum(p[1] for p in points) / len(points)

# ---------- distances ----------
dists = [math.hypot(p[0]-cx, p[1]-cy) for p in points]
mean_dist = sum(dists) / len(dists)

# ---------- keep outer envelope ----------
final = []
for p, d in zip(points, dists):
    if d >= 0.7 * mean_dist:   # KEEP OUTER POINTS ONLY
        final.append(p)

print(f"Before: {len(points)} points")
print(f"After : {len(final)} points")

# ---------- save ----------
with open(OUTPUT, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['x', 'y'])
    for p in final:
        writer.writerow(p)

print("Saved:", OUTPUT)
