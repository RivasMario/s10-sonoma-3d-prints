import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Object 1 (Left object)
mask1 = (verts[:, 0] >= -0.20) & (verts[:, 0] <= 0.08) & \
        (verts[:, 2] >= -0.28) & (verts[:, 2] <= -0.08) & \
        (verts[:, 1] >= 0.003) & (verts[:, 1] <= 0.12)

v1 = verts[mask1]
c1 = colors[mask1]

print(f"Object 1 points: {len(v1)}")

fig, axes = plt.subplots(1, 3, figsize=(18, 6))

# Top View
axes[0].scatter(v1[:, 0], v1[:, 2], c=c1 / 255.0, s=8)
axes[0].set_title("Object 1: Top View (X vs Z)")
axes[0].set_xlabel("X")
axes[0].set_ylabel("Z")
axes[0].axis('equal')
axes[0].grid(True)

# Front View
axes[1].scatter(v1[:, 0], v1[:, 1], c=c1 / 255.0, s=8)
axes[1].set_title("Object 1: Front View (X vs Y)")
axes[1].set_xlabel("X")
axes[1].set_ylabel("Y (Height)")
axes[1].axis('equal')
axes[1].grid(True)

# Side View
axes[2].scatter(v1[:, 2], v1[:, 1], c=c1 / 255.0, s=8)
axes[2].set_title("Object 1: Side View (Z vs Y)")
axes[2].set_xlabel("Z")
axes[2].set_ylabel("Y (Height)")
axes[2].axis('equal')
axes[2].grid(True)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'object1_views.png'), dpi=150)
print("Saved object1_views.png")
