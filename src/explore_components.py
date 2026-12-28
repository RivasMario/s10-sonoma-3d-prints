import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Let's look at everything above the desk surface: Y > 0.005 and Y < 0.15
# Desk surface is around Y = 0.
obj_mask = (verts[:, 1] >= 0.003) & (verts[:, 1] <= 0.15) & \
           (verts[:, 0] >= -0.25) & (verts[:, 0] <= 0.25) & \
           (verts[:, 2] >= -0.30) & (verts[:, 2] <= 0.10)

v_above = verts[obj_mask]
c_above = colors[obj_mask]

print(f"Points above desk: {len(v_above)}")

# Plot high resolution top-down view of all objects above desk
plt.figure(figsize=(14, 12))
plt.scatter(v_above[:, 0], v_above[:, 2], c=c_above / 255.0, s=4)
plt.title("All Points Above Desk (Top View X vs Z)", fontsize=14)
plt.xlabel("X (scan units)")
plt.ylabel("Z (scan units)")
plt.grid(True)
plt.axis('equal')

# Add annotations at several coordinates to identify objects
plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'above_desk_top.png'), dpi=200)
print("Saved above_desk_top.png")
