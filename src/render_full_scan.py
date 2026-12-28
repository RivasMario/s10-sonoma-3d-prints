import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

# Read vertices and UVs from OBJ
verts = []
uvs = []
v_colors = []

# Load texture
tex = Image.open(r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\scan_lighter\3DModel.jpg')
w, h = tex.size

# Sample a subset of vertices
lines_v = []
lines_vt = []
v_to_vt = {}

with open(r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\scan_lighter\3DModel.obj') as f:
    for line in f:
        if line.startswith('v '):
            parts = line.strip().split()
            verts.append([float(parts[1]), float(parts[2]), float(parts[3])])
        elif line.startswith('vt '):
            parts = line.strip().split()
            uvs.append([float(parts[1]), float(parts[2])])
        elif line.startswith('f '):
            parts = line.strip().split()[1:]
            for p in parts:
                sub = p.split('/')
                v_idx = int(sub[0]) - 1
                if len(sub) > 1 and sub[1]:
                    vt_idx = int(sub[1]) - 1
                    if v_idx not in v_to_vt:
                        v_to_vt[v_idx] = vt_idx

verts = np.array(verts)
uvs = np.array(uvs)

print(f"Total verts: {len(verts)}, uvs: {len(uvs)}, mapped: {len(v_to_vt)}")

# Sample colors for vertices
sampled_indices = np.random.choice(len(verts), size=min(40000, len(verts)), replace=False)
pts = verts[sampled_indices]
cols = []

# If we have UVs, sample from texture
tex_np = np.array(tex)
for idx in sampled_indices:
    if idx in v_to_vt and v_to_vt[idx] < len(uvs):
        u, v_coord = uvs[v_to_vt[idx]]
        px = int(np.clip(u * (w - 1), 0, w - 1))
        py = int(np.clip((1.0 - v_coord) * (h - 1), 0, h - 1))
        cols.append(tex_np[py, px, :3] / 255.0)
    else:
        cols.append([0.5, 0.5, 0.5])
cols = np.array(cols)

# Align to desk plane: Y is up in scan
fig = plt.figure(figsize=(16, 12), dpi=150)

# Top view (X vs Z)
ax1 = fig.add_subplot(2, 2, 1)
ax1.scatter(pts[:, 0], pts[:, 2], c=cols, s=1.5)
ax1.set_title("Top View (X vs Z)")
ax1.axis('equal')
ax1.grid(True)

# Front view (X vs Y)
ax2 = fig.add_subplot(2, 2, 2)
ax2.scatter(pts[:, 0], pts[:, 1], c=cols, s=1.5)
ax2.set_title("Front View (X vs Y)")
ax2.axis('equal')
ax2.grid(True)

# Side view (Z vs Y)
ax3 = fig.add_subplot(2, 2, 3)
ax3.scatter(pts[:, 2], pts[:, 1], c=cols, s=1.5)
ax3.set_title("Side View (Z vs Y)")
ax3.axis('equal')
ax3.grid(True)

# 3D view
ax4 = fig.add_subplot(2, 2, 4, projection='3d')
ax4.scatter(pts[:, 0], pts[:, 2], pts[:, 1], c=cols, s=1.5)
ax4.set_title("3D View")
ax4.view_init(elev=35, azim=-60)

plt.tight_layout()
plt.savefig(r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\full_scan_view.png')
print("Saved full scan view!")
