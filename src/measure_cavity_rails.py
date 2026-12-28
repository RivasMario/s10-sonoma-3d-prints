import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Focus on the cavity inside Object 1
mask1 = (verts[:, 0] >= -0.15) & (verts[:, 0] <= 0.08) & \
        (verts[:, 2] >= -0.25) & (verts[:, 2] <= -0.08) & \
        (verts[:, 1] >= 0.005) & (verts[:, 1] <= 0.08)

v1 = verts[mask1]
c1 = colors[mask1]

# Let's inspect vertical slices (cross sections looking from the front, X vs Y) at different depths Z
z_slices = np.linspace(-0.20, -0.12, 5)
fig, axes = plt.subplots(1, 5, figsize=(25, 5))

for i, z_val in enumerate(z_slices):
    s_mask = np.abs(v1[:, 2] - z_val) < 0.008
    vs = v1[s_mask]
    cs = c1[s_mask]
    if len(vs) > 0:
        axes[i].scatter(vs[:, 0], vs[:, 1], c=cs / 255.0, s=12)
        
        # Measure span between left and right walls in this slice
        x_min_wall = np.percentile(vs[:, 0], 5)
        x_max_wall = np.percentile(vs[:, 0], 95)
        axes[i].axvline(x_min_wall, color='r', linestyle='--', alpha=0.5)
        axes[i].axvline(x_max_wall, color='g', linestyle='--', alpha=0.5)
        axes[i].set_title(f"Z = {z_val:.3f}\nSpan: {x_max_wall - x_min_wall:.4f} units", fontsize=11)
    axes[i].set_xlabel("X (scan units)")
    axes[i].set_ylabel("Y (Height above desk)")
    axes[i].axis('equal')
    axes[i].grid(True)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'cavity_slices_z.png'), dpi=150)
print("Saved cavity_slices_z.png")
