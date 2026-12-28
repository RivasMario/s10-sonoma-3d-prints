import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'scan_verts.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Focus on the object area
mask = (verts[:, 0] >= -0.35) & (verts[:, 0] <= 0.1) & \
       (verts[:, 2] >= 0.3) & (verts[:, 2] <= 0.65) & \
       (verts[:, 1] >= 0.15) & (verts[:, 1] <= 0.4)

v_obj = verts[mask]
c_obj = colors[mask]

# Let's identify the desk surface points.
# In the front view, the desk surface is the lower edge of the cluster, or the beige strip.
# Beige strip has high R, G, and moderate B: e.g. R > 150, G > 140, B > 120.
# Let's filter points that belong to the desk / shelf:
desk_mask = (c_obj[:, 0] > 140) & (c_obj[:, 1] > 130) & (c_obj[:, 2] > 110) & \
            (v_obj[:, 2] > 0.5) # Top rail in top view is beige and very planar!

# Let's check how many points in the desk rail
v_desk = v_obj[desk_mask]
print(f"Planar reference points: {len(v_desk)}")

# Fit plane to the desk/rail using SVD (PCA)
centroid = np.mean(v_desk, axis=0)
uu, dd, vv = np.linalg.svd(v_desk - centroid)
normal = vv[2] # Smallest singular value is the normal
if normal[1] < 0:
    normal = -normal

print(f"Fitted plane normal: {normal}")

# Construct rotation matrix R that rotates 'normal' to align with +Y (or +Z)
# Let's align normal with +Y = [0, 1, 0] so Y is vertical (height above desk)!
target_up = np.array([0.0, 1.0, 0.0])
v_cross = np.cross(normal, target_up)
s = np.linalg.norm(v_cross)
c = np.dot(normal, target_up)
vx = np.array([[0, -v_cross[2], v_cross[1]],
               [v_cross[2], 0, -v_cross[0]],
               [-v_cross[1], v_cross[0], 0]])
R = np.eye(3) + vx + (vx @ vx) * ((1 - c) / (s**2 + 1e-12))

# Transform all object points
v_rot = (v_obj - centroid) @ R.T

# Also rotate all points in the entire scan
verts_rot = (verts - centroid) @ R.T

# Let's also find the desk surface height in the rotated frame
desk_y = np.median(v_rot[desk_mask, 1])
print(f"Desk Y in rotated frame: {desk_y}")
v_rot[:, 1] -= desk_y
verts_rot[:, 1] -= desk_y

# Save rotated vertices cache
np.save(os.path.join(scratch_dir, 'verts_leveled.npy'), verts_rot)

# Plot leveled views
fig, axes = plt.subplots(1, 3, figsize=(18, 6))

# Top-down view (X vs Z)
axes[0].scatter(v_rot[:, 0], v_rot[:, 2], c=c_obj / 255.0, s=3)
axes[0].set_title("Leveled Top View (X vs Z)")
axes[0].set_xlabel("X (scan units)")
axes[0].set_ylabel("Z (scan units)")
axes[0].axis('equal')
axes[0].grid(True)

# Front view (X vs Y) - Y is height above desk
axes[1].scatter(v_rot[:, 0], v_rot[:, 1], c=c_obj / 255.0, s=3)
axes[1].set_title("Leveled Front View (X vs Y, Desk at Y=0)")
axes[1].set_xlabel("X (scan units)")
axes[1].set_ylabel("Y (Height above desk)")
axes[1].axis('equal')
axes[1].grid(True)

# Side view (Z vs Y)
axes[2].scatter(v_rot[:, 2], v_rot[:, 1], c=c_obj / 255.0, s=3)
axes[2].set_title("Leveled Side View (Z vs Y, Desk at Y=0)")
axes[2].set_xlabel("Z (scan units)")
axes[2].set_ylabel("Y (Height above desk)")
axes[2].axis('equal')
axes[2].grid(True)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'leveled_views.png'), dpi=150)
print("Saved leveled_views.png")
