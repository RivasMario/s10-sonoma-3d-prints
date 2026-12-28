import os
import numpy as np
import trimesh

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
obj_path = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\scan_lighter\3DModel.obj'
verts_leveled = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Scale factor from Stanley 10-049 knife:
# Knife handle closed length: 107.95 mm
# Knife length in scan units: ~0.1133
scale_factor = 107.95 / 0.1133 # ~952.8 mm/unit

print(f"Using scale factor: {scale_factor:.2f} mm/unit")

# Object 1 vertices
mask1 = (verts_leveled[:, 0] >= -0.15) & (verts_leveled[:, 0] <= 0.08) & \
        (verts_leveled[:, 2] >= -0.25) & (verts_leveled[:, 2] <= -0.08) & \
        (verts_leveled[:, 1] >= 0.005) & (verts_leveled[:, 1] <= 0.10)

v1_mm = verts_leveled[mask1] * scale_factor
c1 = colors[mask1]

print(f"Object 1 points: {len(v1_mm)}")
min_xyz = np.min(v1_mm, axis=0)
max_xyz = np.max(v1_mm, axis=0)
span_xyz = max_xyz - min_xyz

print(f"X span (width):  {span_xyz[0]:.1f} mm  [{min_xyz[0]:.1f} to {max_xyz[0]:.1f}]")
print(f"Y span (height): {span_xyz[1]:.1f} mm  [{min_xyz[1]:.1f} to {max_xyz[1]:.1f}]")
print(f"Z span (depth):  {span_xyz[2]:.1f} mm  [{min_xyz[2]:.1f} to {max_xyz[2]:.1f}]")

# Let's save a PLY / pointcloud or textured mesh of Object 1 so we can examine it in 3D
pcd = trimesh.PointCloud(v1_mm, colors=c1)
pcd.export(os.path.join(scratch_dir, 'scanned_lighter_part_calibrated.ply'))
print("Exported scanned_lighter_part_calibrated.ply")
