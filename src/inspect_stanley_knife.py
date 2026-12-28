import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Stanley knife region
knife_mask = (verts[:, 0] >= 0.12) & (verts[:, 0] <= 0.25) & \
             (verts[:, 1] >= -0.04) & (verts[:, 1] <= 0.04) & \
             (verts[:, 2] >= -0.15) & (verts[:, 2] <= 0.15)

v_k = verts[knife_mask]
c_k = colors[knife_mask]

print(f"Stanley knife points: {len(v_k)}")

fig, axes = plt.subplots(1, 3, figsize=(18, 6))

axes[0].scatter(v_k[:, 0], v_k[:, 2], c=c_k / 255.0, s=8)
axes[0].set_title("Stanley Knife: Top View (X vs Z)")
axes[0].set_xlabel("X (scan units)")
axes[0].set_ylabel("Z (scan units)")
axes[0].axis('equal')
axes[0].grid(True)

axes[1].scatter(v_k[:, 0], v_k[:, 1], c=c_k / 255.0, s=8)
axes[1].set_title("Stanley Knife: Front View (X vs Y)")
axes[1].set_xlabel("X (scan units)")
axes[1].set_ylabel("Y (scan units)")
axes[1].axis('equal')
axes[1].grid(True)

axes[2].scatter(v_k[:, 2], v_k[:, 1], c=c_k / 255.0, s=8)
axes[2].set_title("Stanley Knife: Side View (Z vs Y)")
axes[2].set_xlabel("Z (scan units)")
axes[2].set_ylabel("Y (scan units)")
axes[2].axis('equal')
axes[2].grid(True)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'stanley_knife_isolated.png'), dpi=200)
print("Saved stanley_knife_isolated.png")
