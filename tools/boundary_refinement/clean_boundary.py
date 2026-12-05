#!/usr/bin/env python3
import csv, math

IN_CSV  = "maps/boundary_map.csv"
OUT_CSV = "maps/boundary_map_clean_hull.csv"

JUMP_THRESH = 0.8       # meters: consecutive odom jump bigger than this => discard point
KEEP_PERC   = 0.90      # keep 90% closest-to-centroid points (remove far outliers)

def read_points(path):
    pts = []
    with open(path) as f:
        r = csv.reader(f)
        header = next(r, None)
        for row in r:
            if len(row) < 2: 
                continue
            try:
                x = float(row[0]); y = float(row[1])
                if math.isfinite(x) and math.isfinite(y):
                    pts.append((x,y))
            except:
                pass
    return pts

def remove_jump_points(pts, jump_thresh):
    if not pts: return pts
    out = [pts[0]]
    for p in pts[1:]:
        dx = p[0] - out[-1][0]
        dy = p[1] - out[-1][1]
        if math.hypot(dx, dy) <= jump_thresh:
            out.append(p)
    return out

def centroid(pts):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    return cx, cy

def keep_closest_to_centroid(pts, keep_perc):
    cx, cy = centroid(pts)
    d = [ (math.hypot(p[0]-cx, p[1]-cy), p) for p in pts ]
    d.sort(key=lambda t: t[0])
    k = max(10, int(len(d)*keep_perc))
    return [p for _, p in d[:k]]

def cross(o, a, b):
    return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])

def convex_hull(points):
    # Andrew monotone chain (no dependencies)
    pts = sorted(set(points))
    if len(pts) <= 1:
        return pts

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)

    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)

    hull = lower[:-1] + upper[:-1]
    hull.append(hull[0])  # close loop
    return hull

def save_points(path, pts):
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(["x","y"])
        for x,y in pts:
            w.writerow([x,y])

def main():
    pts = read_points(IN_CSV)
    print("Raw points:", len(pts))

    pts = remove_jump_points(pts, JUMP_THRESH)
    print("After jump filter:", len(pts))

    pts = keep_closest_to_centroid(pts, KEEP_PERC)
    print("After outlier filter:", len(pts))

    hull = convex_hull(pts)
    print("Hull points:", len(hull))

    save_points(OUT_CSV, hull)
    print("Saved:", OUT_CSV)

if __name__ == "__main__":
    main()

