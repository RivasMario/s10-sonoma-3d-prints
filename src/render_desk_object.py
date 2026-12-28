import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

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

# Desk objects: Y between 0.05 and 0.32, X between -0.4 and 0.4, Z between -0.6 and 0.2
mask_desk = (verts[:, 1] >= 0.05) & (verts[:, 1] <= 0.30) & (verts[:, 0] >= -0.4) & (verts[:, 0] <= 0.4) & (verts[:, 2] >= -0.6) & (verts[:, 2] <= 0.2)

pts_desk = verts[mask_desk]
indices_desk = np.where(mask_desk)[0]

cols_desk = []
for idx in indices_desk:
    if idx in v_to_vt and v_to_vt[idx] < len(uvs):
        u, v_coord = uvs[v_to_vt[idx]]
        px = int(np.clip(u * (w - 1), 0, w - 1))
        py = int(np.clip((1.0 - v_coord) * (h - 1), 0, h - 1))
        cols_desk.append(tex_np[py, px, :3] / 255.0)
    else:
        cols_desk.append([0.5, 0.5, 0.5])
cols_desk = np.array(cols_desk)

fig = plt.figure(figsize=(18, 12), dpi=160)

ax1 = fig.add_subplot(2, 2, 1)
ax1.scatter(pts_desk[:, 0], pts_desk[:, 2], c=cols_desk, s=3.0)
ax1.set_title("Top View of Desk Object (X vs Z)")
ax1.axis('equal')
ax1.grid(True)

ax2 = fig.add_subplot(2, 2, 2)
ax2.scatter(pts_desk[:, 0], pts_desk[:, 1], c=cols_desk, s=3.0)
ax2.set_title("Front View of Desk Object (X vs Y)")
ax2.axis('equal')
ax2.grid(True)

ax3 = fig.add_subplot(2, 2, 3)
ax3.scatter(pts_desk[:, 2], pts_desk[:, 1], c=cols_desk, s=3.0)
ax3.set_title("Side View of Desk Object (Z vs Y)")
ax3.axis('equal')
ax3.grid(True)

ax4 = fig.add_subplot(2, 2, 4, projection='3d')
ax4.scatter(pts_desk[:, 0], pts_desk[:, 2], pts_desk[:, 1], c=cols_desk, s=3.0)
ax4.set_title("3D View of Desk Object")
ax4.view_init(elev=28, azim=-65)

plt.tight_layout()
plt.savefig(r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\desk_object_inspection.png')
print("Saved desk object inspection!")
