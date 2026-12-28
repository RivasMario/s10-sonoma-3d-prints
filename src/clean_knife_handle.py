import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Focus on the knife handle:
# X in [0.15, 0.23], Z in [-0.12, 0.05], Y in [-0.035, 0.015]
# Color: dark gray/black (not the beige desk which has R > 150, G > 140)
knife_mask = (verts[:, 0] >= 0.15) & (verts[:, 0] <= 0.23) & \
             (verts[:, 2] >= -0.12) & (verts[:, 2] <= 0.05) & \
             (verts[:, 1] >= -0.035) & (verts[:, 1] <= 0.015) & \
             (colors[:, 0] < 140) # exclude beige desk

vk = verts[knife_mask]
ck = colors[knife_mask]

print(f"Filtered knife handle points: {len(vk)}")

fig, axes = plt.subplots(1, 2, figsize=(14, 7))

axes[0].scatter(vk[:, 0], vk[:, 2], c=ck / 255.0, s=12)
axes[0].set_title("Stanley 10-049 Handle: Top View (X vs Z)")
axes[0].set_xlabel("X (scan units)")
axes[0].set_ylabel("Z (scan units)")
axes[0].axis('equal')
axes[0].grid(True)

axes[1].scatter(vk[:, 0], vk[:, 1], c=ck / 255.0, s=12)
axes[1].set_title("Stanley 10-049 Handle: Front View (X vs Y)")
axes[1].set_xlabel("X (scan units)")
axes[1].set_ylabel("Y (scan units)")
axes[1].axis('equal')
axes[1].grid(True)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'knife_handle_clean.png'), dpi=200)
print("Saved knife_handle_clean.png")
