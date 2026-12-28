import os
import numpy as np

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts_leveled = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Scale factor from Stanley 10-049 knife handle:
# Measured length in scan units: 0.1133
# Ground truth length: 107.95 mm
scale_factor = 107.95 / 0.1133

# Object 1 mask
mask1 = (verts_leveled[:, 0] >= -0.15) & (verts_leveled[:, 0] <= 0.08) & \
        (verts_leveled[:, 2] >= -0.25) & (verts_leveled[:, 2] <= -0.08) & \
        (verts_leveled[:, 1] >= 0.005) & (verts_leveled[:, 1] <= 0.10)

v1_mm = verts_leveled[mask1] * scale_factor
c1 = colors[mask1]

# Center the part at origin
centroid = np.mean(v1_mm, axis=0)
# Make bottom sitting on Z=0, front facing Y+, etc.
# In leveled frame: Y was height above desk. Let's make Z height in standard CAD (X width, Y depth, Z height)
# CAD X = v1_mm[:, 0] - centroid[0]
# CAD Y = v1_mm[:, 2] - centroid[2]
# CAD Z = v1_mm[:, 1] - np.min(v1_mm[:, 1])

cad_pts = np.zeros_like(v1_mm)
cad_pts[:, 0] = v1_mm[:, 0] - centroid[0]
cad_pts[:, 1] = v1_mm[:, 2] - centroid[2]
cad_pts[:, 2] = v1_mm[:, 1] - np.min(v1_mm[:, 1])

ply_path = os.path.join(scratch_dir, 'lighter_housing_calibrated.ply')
with open(ply_path, 'w', encoding='ascii') as f:
    f.write("ply\nformat ascii 1.0\n")
    f.write(f"element vertex {len(cad_pts)}\n")
    f.write("property float x\nproperty float y\nproperty float z\n")
    f.write("property uchar red\nproperty uchar green\nproperty uchar blue\n")
    f.write("end_header\n")
    for (x, y, z), (r, g, b) in zip(cad_pts, c1):
        f.write(f"{x:.3f} {y:.3f} {z:.3f} {int(r)} {int(g)} {int(b)}\n")

print(f"Exported {ply_path} with {len(cad_pts)} points.")
min_c = np.min(cad_pts, axis=0)
max_c = np.max(cad_pts, axis=0)
print(f"CAD X span (Width):  {max_c[0] - min_c[0]:.1f} mm [{min_c[0]:.1f} to {max_c[0]:.1f}]")
print(f"CAD Y span (Depth):  {max_c[1] - min_c[1]:.1f} mm [{min_c[1]:.1f} to {max_c[1]:.1f}]")
print(f"CAD Z span (Height): {max_c[2] - min_c[2]:.1f} mm [{min_c[2]:.1f} to {max_c[2]:.1f}]")
