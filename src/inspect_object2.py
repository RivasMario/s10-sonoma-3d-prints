import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Object 2 (Right object)
mask2 = (verts[:, 0] >= 0.08) & (verts[:, 0] <= 0.16) & \
        (verts[:, 2] >= -0.30) & (verts[:, 2] <= -0.07) & \
        (verts[:, 1] >= 0.003) & (verts[:, 1] <= 0.08)

v2 = verts[mask2]
c2 = colors[mask2]

print(f"Object 2 points: {len(v2)}")

fig, axes = plt.subplots(1, 3, figsize=(18, 6))

# Top View
axes[0].scatter(v2[:, 0], v2[:, 2], c=c2 / 255.0, s=8)
axes[0].set_title("Object 2: Top View (X vs Z)")
axes[0].set_xlabel("X")
axes[0].set_ylabel("Z")
axes[0].axis('equal')
axes[0].grid(True)

# Front View
axes[1].scatter(v2[:, 0], v2[:, 1], c=c2 / 255.0, s=8)
axes[1].set_title("Object 2: Front View (X vs Y)")
axes[1].set_xlabel("X")
axes[1].set_ylabel("Y (Height)")
axes[1].axis('equal')
axes[1].grid(True)

# Side View
axes[2].scatter(v2[:, 2], v2[:, 1], c=c2 / 255.0, s=8)
axes[2].set_title("Object 2: Side View (Z vs Y)")
axes[2].set_xlabel("Z")
axes[2].set_ylabel("Y (Height)")
axes[2].axis('equal')
axes[2].grid(True)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'object2_views.png'), dpi=150)
print("Saved object2_views.png")
