import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
verts = np.load(os.path.join(scratch_dir, 'scan_verts.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# In scan_desk_zoomed.png:
# X in [-0.4, 0.3], Z in [0.2, 0.9], Y in [0.1, 0.6] contains the desk and the objects.
mask = (verts[:, 0] >= -0.4) & (verts[:, 0] <= 0.35) & \
       (verts[:, 2] >= 0.2) & (verts[:, 2] <= 0.9) & \
       (verts[:, 1] >= 0.1) & (verts[:, 1] <= 0.55)

v_crop = verts[mask]
c_crop = colors[mask]

print("Cropped points:", len(v_crop))

# Let's inspect the wooden wrist rest / desk plane points.
# The wooden wrist rest is orange/brownish, desk is light/dark gray.
# In the front view (X vs Y): Y goes from 0.1 to 0.4.
# Notice the line of the desk running from (X=-0.4, Y=0.28) to (X=0.3, Y=0.15) or similar.
# Let's fit a plane to the desk surface.
# Notice in top view:
# There is a rail/edge running along X vs Z, and the table surface.
# Let's find the plane using RANSAC on the lower boundary points or flat desk points.

# Let's save a detailed top-down and 3D scatter to accurately identify the knife and lighter
fig, axes = plt.subplots(1, 2, figsize=(16, 8))
axes[0].scatter(v_crop[:, 0], v_crop[:, 2], c=c_crop / 255.0, s=2)
axes[0].set_title("X vs Z (Top)")
axes[0].set_xlabel("X")
axes[0].set_ylabel("Z")
axes[0].grid(True)

axes[1].scatter(v_crop[:, 0], v_crop[:, 1], c=c_crop / 255.0, s=2)
axes[1].set_title("X vs Y (Front)")
axes[1].set_xlabel("X")
axes[1].set_ylabel("Y")
axes[1].grid(True)

plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'crop_views.png'), dpi=150)
print("Saved crop_views.png")
