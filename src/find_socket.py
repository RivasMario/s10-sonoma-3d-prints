import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# In object1_views.png and crop_housing.jpg:
# The cigarette lighter housing is in Object 1.
# Let's locate the cylindrical socket / circular opening of the cigarette lighter.
# In object1_views.png, Top View has X in [-0.10, 0.08], Z in [-0.20, -0.10].
# Let's look at the circular socket:
# In crop_housing.jpg, the socket was near the top of the housing.

# Let's crop Object 1 in slices along X and Z to locate the round cylindrical lighter bore:
mask1 = (verts[:, 0] >= -0.15) & (verts[:, 0] <= 0.08) & \
        (verts[:, 2] >= -0.25) & (verts[:, 2] <= -0.08) & \
        (verts[:, 1] >= 0.005) & (verts[:, 1] <= 0.10)

v1 = verts[mask1]
c1 = colors[mask1]

print(f"Total points in housing: {len(v1)}")

# Let's render horizontal slices at different heights Y to see the cross sections (including the lighter cylinder)
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
axes = axes.flatten()

y_slices = np.linspace(0.01, 0.06, 6)
for i, y_val in enumerate(y_slices):
    s_mask = np.abs(v1[:, 1] - y_val) < 0.005
    vs = v1[s_mask]
    cs = c1[s_mask]
    if len(vs) > 0:
        axes[i].scatter(vs[:, 0], vs[:, 2], c=cs / 255.0, s=8)
    axes[i].set_title(f"Cross section at Y = {y_val:.3f} scan units", fontsize=11)
    axes[i].set_xlabel("X (scan units)")
    axes[i].set_ylabel("Z (scan units)")
    axes[i].axis('equal')
    axes[i].grid(True)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'housing_cross_sections.png'), dpi=150)
print("Saved housing_cross_sections.png")
