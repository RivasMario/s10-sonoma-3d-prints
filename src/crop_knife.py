import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Crop around the knife
knife_mask = (verts[:, 0] >= 0.08) & (verts[:, 0] <= 0.25) & \
             (verts[:, 2] >= -0.25) & (verts[:, 2] <= 0.02) & \
             (verts[:, 1] >= -0.03) & (verts[:, 1] <= 0.10)

v_k = verts[knife_mask]
c_k = colors[knife_mask]

print(f"Knife points: {len(v_k)}")

# Let's save a detailed top-down view of the knife with coordinates and high dpi
fig, axes = plt.subplots(1, 2, figsize=(16, 8))

# Top view (X vs Z)
sc1 = axes[0].scatter(v_k[:, 0], v_k[:, 2], c=c_k / 255.0, s=8)
axes[0].set_title("Stanley Knife: Top View (X vs Z)")
axes[0].set_xlabel("X (scan units)")
axes[0].set_ylabel("Z (scan units)")
axes[0].axis('equal')
axes[0].grid(True)

# Front view (X vs Y)
sc2 = axes[1].scatter(v_k[:, 0], v_k[:, 1], c=c_k / 255.0, s=8)
axes[1].set_title("Stanley Knife: Front View (X vs Y)")
axes[1].set_xlabel("X (scan units)")
axes[1].set_ylabel("Y (Height above desk)")
axes[1].axis('equal')
axes[1].grid(True)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'knife_crop.png'), dpi=200)
print("Saved knife_crop.png")
