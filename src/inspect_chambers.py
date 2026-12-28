import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Focus on the two chambers:
# X in [-0.11, 0.08], Y in [0.00, 0.07], Z in [-0.17, -0.11]
c_mask = (verts[:, 0] >= -0.11) & (verts[:, 0] <= 0.08) & \
         (verts[:, 1] >= 0.00) & (verts[:, 1] <= 0.07) & \
         (verts[:, 2] >= -0.17) & (verts[:, 2] <= -0.11)

vc = verts[c_mask]
cc = colors[c_mask]

fig = plt.figure(figsize=(16, 12))

# Front View looking into the chambers
ax1 = fig.add_subplot(2, 2, 1)
ax1.scatter(vc[:, 0], vc[:, 1], c=cc/255.0, s=15)
ax1.set_title("Front View Looking Directly Into Sockets (X vs Y)")
ax1.set_xlabel("X (scan units)")
ax1.set_ylabel("Y (Height)")
ax1.axis('equal')
ax1.grid(True)

# Top View
ax2 = fig.add_subplot(2, 2, 2)
ax2.scatter(vc[:, 0], vc[:, 2], c=cc/255.0, s=15)
ax2.set_title("Top View of Socket Chambers (X vs Z)")
ax2.set_xlabel("X (scan units)")
ax2.set_ylabel("Z (Depth)")
ax2.axis('equal')
ax2.grid(True)

# 3D View
ax3 = fig.add_subplot(2, 1, 2, projection='3d')
ax3.scatter(vc[:, 0], vc[:, 2], vc[:, 1], c=cc/255.0, s=10)
ax3.set_title("3D Perspective of Socket Assembly")
ax3.set_xlabel("X")
ax3.set_ylabel("Z")
ax3.set_zlabel("Y")
ax3.view_init(elev=20, azim=-75)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'chambers_closeup.png'), dpi=200)
print("Saved chambers_closeup.png")
