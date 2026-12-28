import os
import numpy as np
from stl import mesh
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import to_rgb

SLEEVE_PATH = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\stls\accessories\S10_lighter_replacement_sleeve.stl'
DRAWER_PATH = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\stls\accessories\S10_lighter_slide_drawer.stl'
OUT_IMG = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\docs\s10_lighter_drawer_system_render.png'
ARTIFACT_IMG = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\s10_lighter_drawer_render.png'

sleeve_mesh = mesh.Mesh.from_file(SLEEVE_PATH)
drawer_mesh = mesh.Mesh.from_file(DRAWER_PATH)

def compute_shaded_faces(m, base_color_hex, light_dir=np.array([0.5, 0.7, 0.8])):
    # Normalize light direction
    light_dir = light_dir / np.linalg.norm(light_dir)
    
    # Calculate face normals
    v0 = m.vectors[:, 0]
    v1 = m.vectors[:, 1]
    v2 = m.vectors[:, 2]
    normals = np.cross(v1 - v0, v2 - v0)
    norm_lens = np.linalg.norm(normals, axis=1, keepdims=True)
    norm_lens[norm_lens == 0] = 1.0
    normals = normals / norm_lens
    
    # Dot product for diffuse lighting
    dots = np.clip(np.dot(normals, light_dir), 0.0, 1.0)
    # Ambient + Diffuse
    intensity = 0.35 + 0.65 * dots
    
    base_rgb = np.array(to_rgb(base_color_hex))
    face_colors = np.zeros((len(m.vectors), 4))
    face_colors[:, :3] = np.outer(intensity, base_rgb)
    face_colors[:, 3] = 1.0 # Fully opaque for crisp depth buffering
    
    return m.vectors, face_colors

sleeve_vecs, sleeve_colors = compute_shaded_faces(sleeve_mesh, '#475569') # Gunmetal / slate
drawer_vecs, drawer_colors = compute_shaded_faces(drawer_mesh, '#f97316') # Vibrant GM Amber / Orange

fig = plt.figure(figsize=(19, 13), dpi=180, facecolor='#0b0f17')

def style_ax(ax, title):
    ax.set_facecolor('#111827')
    ax.set_title(title, color='#f8fafc', fontsize=13, fontweight='bold', pad=10)
    ax.grid(True, color='#1e293b', linestyle=':', linewidth=0.6, alpha=0.7)
    ax.xaxis.pane.fill = False
    ax.yaxis.pane.fill = False
    ax.zaxis.pane.fill = False
    ax.xaxis.pane.set_edgecolor('#1e293b')
    ax.yaxis.pane.set_edgecolor('#1e293b')
    ax.zaxis.pane.set_edgecolor('#1e293b')
    ax.tick_params(colors='#64748b', labelsize=8)
    ax.set_xlabel('X (Width mm)', color='#94a3b8', fontsize=9, labelpad=3)
    ax.set_ylabel('Y (Height mm)', color='#94a3b8', fontsize=9, labelpad=3)
    ax.set_zlabel('Z (Depth mm)', color='#94a3b8', fontsize=9, labelpad=3)

# 1. Receiver Sleeve
ax1 = fig.add_subplot(2, 2, 1, projection='3d')
poly1 = Poly3DCollection(sleeve_vecs, facecolors=sleeve_colors, edgecolors='#1e293b', linewidths=0.15)
ax1.add_collection3d(poly1)
ax1.set_xlim([-45, 45])
ax1.set_ylim([-25, 38])
ax1.set_zlim([-55, 15])
ax1.view_init(elev=26, azim=-125)
style_ax(ax1, "1. Outer Dash Receiver Sleeve\n(Replaces Socket Pod • Retains OEM Top Screw Tab)")

# 2. Sliding Drawer Box
ax2 = fig.add_subplot(2, 2, 2, projection='3d')
poly2 = Poly3DCollection(drawer_vecs, facecolors=drawer_colors, edgecolors='#9a3412', linewidths=0.15)
ax2.add_collection3d(poly2)
ax2.set_xlim([-45, 45])
ax2.set_ylim([-25, 25])
ax2.set_zlim([-55, 15])
ax2.view_init(elev=28, azim=-125)
style_ax(ax2, "2. Slide-Out Storage Tray / Drawer\n(Open-Top Cargo Vault • Bilateral Glide Rails • Finger Scoop)")

# 3. Assembled System: Closed (Flush Stowed State)
ax3 = fig.add_subplot(2, 2, 3, projection='3d')
poly3_sleeve = Poly3DCollection(sleeve_vecs, facecolors=sleeve_colors, edgecolors='#1e293b', linewidths=0.15)
poly3_drawer = Poly3DCollection(drawer_vecs, facecolors=drawer_colors, edgecolors='#9a3412', linewidths=0.15)
ax3.add_collection3d(poly3_sleeve)
ax3.add_collection3d(poly3_drawer)
ax3.set_xlim([-45, 45])
ax3.set_ylim([-25, 38])
ax3.set_zlim([-55, 15])
ax3.view_init(elev=22, azim=-135)
style_ax(ax3, "3. Assembled System: Closed (Flush Stowed State)\n(Clean Factory Fit • Recessed Undercut Ledge)")

# 4. Assembled System: Pulled-Out (+32mm Extension)
ax4 = fig.add_subplot(2, 2, 4, projection='3d')
drawer_open_vecs = drawer_vecs.copy()
drawer_open_vecs[:, :, 2] += 32.0 # Pull forward towards driver by 32mm

# Recompute lighting for open drawer
poly4_sleeve = Poly3DCollection(sleeve_vecs, facecolors=sleeve_colors, edgecolors='#1e293b', linewidths=0.15)
poly4_drawer = Poly3DCollection(drawer_open_vecs, facecolors=drawer_colors, edgecolors='#9a3412', linewidths=0.15)
ax4.add_collection3d(poly4_sleeve)
ax4.add_collection3d(poly4_drawer)
ax4.set_xlim([-45, 45])
ax4.set_ylim([-25, 38])
ax4.set_zlim([-55, 45])
ax4.view_init(elev=32, azim=-125)
style_ax(ax4, "4. Assembled System: Extended (+32mm Travel)\n(Smooth Glide • Quick-Access EDC Storage Vault)")

fig.suptitle("1995 GMC Sonoma / Chevy S10 Dashboard Cigarette Lighter to Slide-Out Drawer Conversion", 
             color='#38bdf8', fontsize=17, fontweight='heavy', y=0.98)

# Add informative footer
fig.text(0.5, 0.015, 
         "Reverse-Engineered & Calibrated from 3D Photogrammetry Scan (Stanley 10-049 Benchmark)  •  Direct Fit to OEM Dash Opening  •  Print in PETG/ABS/ASA",
         ha='center', color='#94a3b8', fontsize=10, style='italic')

plt.tight_layout(rect=[0.02, 0.03, 0.98, 0.95])
plt.savefig(OUT_IMG, dpi=180, facecolor=fig.get_facecolor(), edgecolor='none')
plt.savefig(ARTIFACT_IMG, dpi=180, facecolor=fig.get_facecolor(), edgecolor='none')
print(f"Render successfully saved to {OUT_IMG} and {ARTIFACT_IMG}")
