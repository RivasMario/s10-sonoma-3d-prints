import os
import numpy as np
from stl import mesh
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import to_rgb

ASHTRAY_PATH = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\stls\ashtray\sonoma_1995_true_wedge_drawer.stl'
LIGHTER_DRAWER_PATH = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\stls\accessories\S10_lighter_slide_drawer.stl'
LIGHTER_SLEEVE_PATH = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\stls\accessories\S10_lighter_replacement_sleeve.stl'
OUT_IMG = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\docs\ashtray_vs_lighter_drawer_comparison.png'
ARTIFACT_IMG = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\ashtray_vs_lighter_drawer_comparison.png'

m_ashtray = mesh.Mesh.from_file(ASHTRAY_PATH)
m_drawer = mesh.Mesh.from_file(LIGHTER_DRAWER_PATH)
m_sleeve = mesh.Mesh.from_file(LIGHTER_SLEEVE_PATH)

def compute_shaded_faces(m, base_color_hex, light_dir=np.array([0.4, 0.6, 0.8])):
    light_dir = light_dir / np.linalg.norm(light_dir)
    v0 = m.vectors[:, 0]
    v1 = m.vectors[:, 1]
    v2 = m.vectors[:, 2]
    normals = np.cross(v1 - v0, v2 - v0)
    norm_lens = np.linalg.norm(normals, axis=1, keepdims=True)
    norm_lens[norm_lens == 0] = 1.0
    normals = normals / norm_lens
    dots = np.clip(np.dot(normals, light_dir), 0.0, 1.0)
    intensity = 0.35 + 0.65 * dots
    base_rgb = np.array(to_rgb(base_color_hex))
    face_colors = np.zeros((len(m.vectors), 4))
    face_colors[:, :3] = np.outer(intensity, base_rgb)
    face_colors[:, 3] = 1.0
    return m.vectors, face_colors

ashtray_vecs, ashtray_cols = compute_shaded_faces(m_ashtray, '#1e3a5f') # Factory GM Blue/Slate
drawer_vecs, drawer_cols = compute_shaded_faces(m_drawer, '#d97706') # Amber
sleeve_vecs, sleeve_cols = compute_shaded_faces(m_sleeve, '#475569') # Slate

# Downsample for quick crisp render
def downsample(vecs, cols, max_n=6000):
    if len(vecs) > max_n:
        step = int(np.ceil(len(vecs) / max_n))
        return vecs[::step], cols[::step]
    return vecs, cols

ashtray_v_ds, ashtray_c_ds = downsample(ashtray_vecs, ashtray_cols, 7000)
drawer_v_ds, drawer_c_ds = downsample(drawer_vecs, drawer_cols, 5000)

fig = plt.figure(figsize=(20, 11), dpi=180, facecolor='#0b0f17')

# Panel 1: The REAL Factory Ashtray Replacement Drawer (sonoma_1995_true_wedge_drawer.stl)
ax1 = fig.add_subplot(1, 2, 1, projection='3d')
poly1 = Poly3DCollection(ashtray_v_ds, facecolors=ashtray_c_ds, edgecolors='#0f172a', linewidths=0.15)
ax1.add_collection3d(poly1)
ax1.set_xlim([-55, 55])
ax1.set_ylim([-20, 150])
ax1.set_zlim([-115, 35])
ax1.view_init(elev=22, azim=-125)
ax1.set_facecolor('#111827')
ax1.set_title("A. FACTORY ASHTRAY REPLACEMENT DRAWER\n(GM Part # 15698461 • sonoma_1995_true_wedge_drawer.stl)", 
              color='#38bdf8', fontsize=13, fontweight='bold', pad=12)
ax1.tick_params(colors='#64748b', labelsize=8)
ax1.set_xlabel('X (Width 90.5 mm)', color='#94a3b8', fontsize=9)
ax1.set_ylabel('Y (Depth 138 mm)', color='#94a3b8', fontsize=9)
ax1.set_zlabel('Z (Height 134 mm)', color='#94a3b8', fontsize=9)

# Panel 2: The Cigarette Lighter Socket Replacement Drawer (S10_lighter_slide_drawer.stl)
ax2 = fig.add_subplot(1, 2, 2, projection='3d')
poly2 = Poly3DCollection(drawer_v_ds, facecolors=drawer_c_ds, edgecolors='#78350f', linewidths=0.15)
ax2.add_collection3d(poly2)
ax2.set_xlim([-45, 45])
ax2.set_ylim([-30, 30])
ax2.set_zlim([-55, 15])
ax2.view_init(elev=24, azim=-125)
ax2.set_facecolor('#111827')
ax2.set_title("B. CIGARETTE LIGHTER SOCKET POD CONVERSION\n(Replaces 78x42mm 12V Socket Pod • S10_lighter_slide_drawer.stl)", 
              color='#f59e0b', fontsize=13, fontweight='bold', pad=12)
ax2.tick_params(colors='#64748b', labelsize=8)
ax2.set_xlabel('X (Width 67 mm)', color='#94a3b8', fontsize=9)
ax2.set_ylabel('Y (Height 33 mm)', color='#94a3b8', fontsize=9)
ax2.set_zlabel('Z (Depth 46 mm)', color='#94a3b8', fontsize=9)

fig.suptitle("1995 GMC Sonoma / Chevy S10 Dashboard: Ashtray Drawer vs. Lighter Socket Pod", 
             color='#f8fafc', fontsize=16, fontweight='heavy', y=0.97)

fig.text(0.5, 0.03, 
         "Left: Full-Size 1995 GM Wedge Ashtray Drawer (11.14° Tilt, Top Ribbed Scallop, 324 cm³ Vault, HVAC Wedge)   |   Right: Auxiliary Lighter Pod Mini-Drawer",
         ha='center', color='#94a3b8', fontsize=10, style='italic')

plt.tight_layout(rect=[0.02, 0.05, 0.98, 0.94])
plt.savefig(OUT_IMG, dpi=180, facecolor=fig.get_facecolor(), edgecolor='none')
plt.savefig(ARTIFACT_IMG, dpi=180, facecolor=fig.get_facecolor(), edgecolor='none')
print(f"Comparison saved to {OUT_IMG} and {ARTIFACT_IMG}")
