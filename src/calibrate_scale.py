import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Filter points above desk excluding the background desk rail
# In above_desk_top.png:
# Background rail is Z > -0.07 (and tilted: Z > -0.07 + 0.4 * (X + 0.2))
# Objects are in Z < -0.07
obj_mask = (verts[:, 1] >= 0.002) & (verts[:, 1] <= 0.12) & \
           (verts[:, 0] >= -0.18) & (verts[:, 0] <= 0.18) & \
           (verts[:, 2] >= -0.32) & (verts[:, 2] <= -0.07)

v_objs = verts[obj_mask]
c_objs = colors[obj_mask]

# Separate knife vs lighter housing
# Knife is on the right: X > 0.08 (or X roughly > 0.08)
# But let's inspect the gap between lighter housing and knife.
# In above_desk_top.png, around X = 0.08 - 0.10, let's see where the separation is.
knife_mask = (v_objs[:, 0] >= 0.09)
lighter_mask = (v_objs[:, 0] <= 0.08)

v_knife = v_objs[knife_mask]
c_knife = c_objs[knife_mask]

v_lighter = v_objs[lighter_mask]
c_lighter = c_objs[lighter_mask]

print(f"Knife points: {len(v_knife)}")
print(f"Lighter housing points: {len(v_lighter)}")

# Analyze Knife:
# Compute PCA on knife to find its principal axis of length
k_mean = np.mean(v_knife, axis=0)
k_uu, k_dd, k_vv = np.linalg.svd(v_knife - k_mean)
k_axis_len = k_vv[0] # Primary length vector
k_axis_width = k_vv[1]
k_axis_thick = k_vv[2]

# Project knife points onto length axis
k_proj_len = (v_knife - k_mean) @ k_axis_len
k_proj_width = (v_knife - k_mean) @ k_axis_width
k_proj_thick = (v_knife - k_mean) @ k_axis_thick

k_len_min, k_len_max = np.percentile(k_proj_len, [0.5, 99.5])
k_scan_length = k_len_max - k_len_min

k_width_min, k_width_max = np.percentile(k_proj_width, [1.0, 99.0])
k_scan_width = k_width_max - k_width_min

k_thick_min, k_thick_max = np.percentile(k_proj_thick, [1.0, 99.0])
k_scan_thick = k_thick_max - k_thick_min

print("\n--- STANLEY 10-049 KNIFE IN SCAN UNITS ---")
print(f"Scan Length: {k_scan_length:.5f}")
print(f"Scan Width:  {k_scan_width:.5f}")
print(f"Scan Thick:  {k_scan_thick:.5f}")

# Ground truth Stanley 10-049:
# Closed handle length: 4-1/4 inches = 107.95 mm
# Width: ~28 mm
# Thickness: ~12 mm
KNOWN_KNIFE_LEN_MM = 107.95
scale_factor = KNOWN_KNIFE_LEN_MM / k_scan_length # mm per scan unit

print(f"\nSCALE FACTOR: {scale_factor:.3f} mm per scan unit")
print(f"Derived Knife Width:     {k_scan_width * scale_factor:.1f} mm (Expected ~28 mm)")
print(f"Derived Knife Thickness: {k_scan_thick * scale_factor:.1f} mm (Expected ~12 mm)")

# Now analyze Lighter Housing in calibrated millimeters:
v_lighter_mm = v_lighter * scale_factor

l_x_min, l_x_max = np.percentile(v_lighter_mm[:, 0], [0.5, 99.5])
l_y_min, l_y_max = np.percentile(v_lighter_mm[:, 1], [0.5, 99.5])
l_z_min, l_z_max = np.percentile(v_lighter_mm[:, 2], [0.5, 99.5])

print("\n--- S10/SONOMA LIGHTER & ASHTRAY ASSEMBLY (CALIBRATED MM) ---")
print(f"Width (X span):  {l_x_max - l_x_min:.1f} mm")
print(f"Height (Y span): {l_y_max - l_y_min:.1f} mm")
print(f"Depth (Z span):  {l_z_max - l_z_min:.1f} mm")

# Plot side-by-side verification
fig, axes = plt.subplots(2, 2, figsize=(16, 14))

# Knife isolated view
axes[0, 0].scatter(k_proj_len * scale_factor, k_proj_width * scale_factor, c=c_knife / 255.0, s=8)
axes[0, 0].set_title(f"Stanley 10-049 Calibrated Profile (Length: {k_scan_length * scale_factor:.1f}mm)", fontsize=12)
axes[0, 0].set_xlabel("Length along axis (mm)")
axes[0, 0].set_ylabel("Width (mm)")
axes[0, 0].axis('equal')
axes[0, 0].grid(True)

# Knife 3D view
ax_k3d = fig.add_subplot(2, 2, 2, projection='3d')
ax_k3d.scatter(v_knife[:, 0] * scale_factor, v_knife[:, 2] * scale_factor, v_knife[:, 1] * scale_factor, c=c_knife / 255.0, s=4)
ax_k3d.set_title("Stanley Knife 3D Point Cloud", fontsize=12)
ax_k3d.set_xlabel("X (mm)")
ax_k3d.set_ylabel("Z (mm)")
ax_k3d.set_zlabel("Y (mm)")

# Lighter housing top view (X vs Z in mm)
axes[1, 0].scatter(v_lighter_mm[:, 0], v_lighter_mm[:, 2], c=c_lighter / 255.0, s=6)
axes[1, 0].set_title(f"Lighter & Ashtray Housing Top View (Width: {l_x_max - l_x_min:.1f}mm)", fontsize=12)
axes[1, 0].set_xlabel("X (mm)")
axes[1, 0].set_ylabel("Z (mm)")
axes[1, 0].axis('equal')
axes[1, 0].grid(True)

# Lighter housing front view (X vs Y in mm)
axes[1, 1].scatter(v_lighter_mm[:, 0], v_lighter_mm[:, 1], c=c_lighter / 255.0, s=6)
axes[1, 1].set_title(f"Lighter & Ashtray Housing Front View (Height: {l_y_max - l_y_min:.1f}mm)", fontsize=12)
axes[1, 1].set_xlabel("X (mm)")
axes[1, 1].set_ylabel("Y (mm)")
axes[1, 1].axis('equal')
axes[1, 1].grid(True)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'calibration_and_segmentation.png'), dpi=200)
print("\nSaved calibration_and_segmentation.png")
