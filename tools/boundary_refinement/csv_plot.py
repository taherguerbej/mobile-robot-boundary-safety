import csv
import matplotlib.pyplot as plt
import os

FILE = os.path.expanduser('maps/boundary_map_interpolated.csv')

x, y = [], []

with open(FILE, 'r') as f:
    reader = csv.reader(f)
    next(reader)  # skip header
    for row in reader:
        x.append(float(row[0]))
        y.append(float(row[1]))

plt.figure(figsize=(6,6))
plt.plot(x, y, 'o-', markersize=2)
plt.xlabel('x [m]')
plt.ylabel('y [m]')
plt.title('Patrol Path from CSV')
plt.axis('equal')
plt.grid(True)
plt.show()
