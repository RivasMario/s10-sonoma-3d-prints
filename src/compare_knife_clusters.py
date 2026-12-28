import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# In calibrate_scale.py:
# knife_mask was (verts[:, 0] >= 0.09) in obj_mask:
obj_mask = (verts[:, 1] >= 0.002) & (verts[:, 1] <= 0.12) & \
           (verts[:, 0] >= -0.18) & (verts[:, 0] <= 0.18) & \
           (verts[:, 2] >= -0.32) & (verts[:, 2] <= -0.07)

v_objs = verts[obj_mask]
c_objs = colors[obj_mask]

# Right cluster (knife region in calibrate_scale.py)
k_mask = v_objs[:, 0] >= 0.08
vk_calib = v_objs[k_mask]
ck_calib = c_objs[k_mask]

fig, axes = plt.subplots(1, 2, figsize=(16, 8))
axes[0].scatter(vk_calib[:, 0], vk_calib[:, 2], c=ck_calib/255.0, s=8)
axes[0].set_title(f"Cluster at X >= 0.08 (Points: {len(vk_calib)})\nZ range: {np.min(vk_calib[:, 2]):.3f} to {np.max(vk_calib[:, 2]):.3f} (span: {np.max(vk_calib[:, 2]) - np.min(vk_calib[:, 2]):.3f})")
axes[0].set_xlabel("X (scan units)")
axes[0].set_ylabel("Z (scan units)")
axes[0].axis('equal')
axes[0].grid(True)

# Now look at the cluster where the embossed 'STANLEY' text was found (X ~ 0.18, Z ~ -0.05)
k_text_mask = (verts[:, 0] >= 0.14) & (verts[:, 0] <= 0.24) & \
              (verts[:, 2] >= -0.12) & (verts[:, 2] <= 0.06) & \
              (verts[:, 1] >= -0.04) & (verts[:, 1] <= 0.02)
vk_text = verts[k_text_mask]
ck_text = colors[k_text_mask]

axes[1].scatter(vk_text[:, 0], vk_text[:, 2], c=ck_text/255.0, s=8)
axes[1].set_title(f"Cluster with 'STANLEY' Text (Points: {len(vk_text)})\nZ range: {np.min(vk_text[:, 2]):.3f} to {np.max(vk_text[:, 2]):.3f} (span: {np.max(vk_text[:, 2]) - np.min(vk_text[:, 2]):.3f})")
axes[1].set_xlabel("X (scan units)")
axes[1].set_ylabel("Z (scan units)")
axes[1].axis('equal')
axes[1].grid(True)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'knife_comparison.png'), dpi=150)
print("Saved knife_comparison.png")
