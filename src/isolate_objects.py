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

print(f"Object points: {len(v_obj)}")

fig = plt.figure(figsize=(18, 12))

# Top view
ax1 = fig.add_subplot(2, 2, 1)
ax1.scatter(v_obj[:, 0], v_obj[:, 2], c=c_obj / 255.0, s=4)
ax1.set_title("Object Region: Top View (X vs Z)")
ax1.set_xlabel("X")
ax1.set_ylabel("Z")
ax1.grid(True)

# Front view
ax2 = fig.add_subplot(2, 2, 2)
ax2.scatter(v_obj[:, 0], v_obj[:, 1], c=c_obj / 255.0, s=4)
ax2.set_title("Object Region: Front View (X vs Y)")
ax2.set_xlabel("X")
ax2.set_ylabel("Y")
ax2.grid(True)

# Side view
ax3 = fig.add_subplot(2, 2, 3)
ax3.scatter(v_obj[:, 2], v_obj[:, 1], c=c_obj / 255.0, s=4)
ax3.set_title("Object Region: Side View (Z vs Y)")
ax3.set_xlabel("Z")
ax3.set_ylabel("Y")
ax3.grid(True)

# 3D view
ax4 = fig.add_subplot(2, 2, 4, projection='3d')
ax4.scatter(v_obj[:, 0], v_obj[:, 2], v_obj[:, 1], c=c_obj / 255.0, s=2)
ax4.set_title("Object Region: 3D Isometric")
ax4.set_xlabel("X")
ax4.set_ylabel("Z")
ax4.set_zlabel("Y")
ax4.view_init(elev=35, azim=-60)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'object_closeup.png'), dpi=200)
print("Saved object_closeup.png")
