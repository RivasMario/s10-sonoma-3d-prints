import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

# Read vertices and UVs from OBJ
verts = []
uvs = []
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

tex = Image.open(r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\scan_lighter\3DModel.jpg')
w, h = tex.size
tex_np = np.array(tex)

# Focus on the blue object: Y > 0.35
mask_blue = (verts[:, 1] > 0.35) & (verts[:, 0] > -0.6) & (verts[:, 0] < 0.5)

pts_blue = verts[mask_blue]
indices_blue = np.where(mask_blue)[0]

cols_blue = []
for idx in indices_blue:
    if idx in v_to_vt and v_to_vt[idx] < len(uvs):
        u, v_coord = uvs[v_to_vt[idx]]
        px = int(np.clip(u * (w - 1), 0, w - 1))
        py = int(np.clip((1.0 - v_coord) * (h - 1), 0, h - 1))
        cols_blue.append(tex_np[py, px, :3] / 255.0)
    else:
        cols_blue.append([0.2, 0.4, 0.8])
cols_blue = np.array(cols_blue)

fig = plt.figure(figsize=(18, 12), dpi=160)

ax1 = fig.add_subplot(2, 2, 1)
ax1.scatter(pts_blue[:, 0], pts_blue[:, 2], c=cols_blue, s=3.0)
ax1.set_title("Top View of Blue Object (X vs Z)")
ax1.axis('equal')
ax1.grid(True)

ax2 = fig.add_subplot(2, 2, 2)
ax2.scatter(pts_blue[:, 0], pts_blue[:, 1], c=cols_blue, s=3.0)
ax2.set_title("Front View of Blue Object (X vs Y)")
ax2.axis('equal')
ax2.grid(True)

ax3 = fig.add_subplot(2, 2, 3)
ax3.scatter(pts_blue[:, 2], pts_blue[:, 1], c=cols_blue, s=3.0)
ax3.set_title("Side View of Blue Object (Z vs Y)")
ax3.axis('equal')
ax3.grid(True)

ax4 = fig.add_subplot(2, 2, 4, projection='3d')
ax4.scatter(pts_blue[:, 0], pts_blue[:, 2], pts_blue[:, 1], c=cols_blue, s=3.0)
ax4.set_title("3D View of Blue Object")
ax4.view_init(elev=25, azim=-45)

plt.tight_layout()
plt.savefig(r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\blue_object_inspection.png')
print("Saved blue object inspection!")
