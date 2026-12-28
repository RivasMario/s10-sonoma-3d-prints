import os
import numpy as np
from stl import mesh
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import to_rgb
from PIL import Image

STL_PATH = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\stls\ashtray\sonoma_1995_true_wedge_drawer.stl'
OUT_IMG = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\docs\photo_to_cad_verification.png'
ARTIFACT_IMG = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\photo_to_cad_verification.png'
OFFSET_ANALYSIS_IMG = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\ashtray_faceplate_offset_analysis.png'

m = mesh.Mesh.from_file(STL_PATH)

def compute_shaded_faces(m, base_color_hex='#38bdf8', light_dir=np.array([0.5, 0.4, 0.76])):
    light_dir = light_dir / np.linalg.norm(light_dir)
    v0 = m.vectors[:, 0]
    v1 = m.vectors[:, 1]
    v2 = m.vectors[:, 2]
    normals = np.cross(v1 - v0, v2 - v0)
    norm_lens = np.linalg.norm(normals, axis=1, keepdims=True)
    norm_lens[norm_lens == 0] = 1.0
    normals = normals / norm_lens
    dots = np.clip(np.dot(normals, light_dir), 0.0, 1.0)
    intensity = 0.45 + 0.55 * dots
    base_rgb = np.array(to_rgb(base_color_hex))
    face_colors = np.zeros((len(m.vectors), 4))
    face_colors[:, :3] = np.outer(intensity, base_rgb)
    face_colors[:, 3] = 0.95
    return m.vectors, face_colors

vecs, cols = compute_shaded_faces(m, '#60a5fa', light_dir=np.array([0.4, -0.6, 0.7]))

step = max(1, len(vecs) // 9000)
vecs_ds = vecs[::step]
cols_ds = cols[::step]

# Load reference photos
crop_side = Image.open(r'C:\Users\v-mariorivas\Downloads\side_profile_crop.jpg')
crop_top_grid = Image.open(r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\measured_top_grid_lines.jpg')
crop_dash_open = Image.open(r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\PXL_20261015_042219838.jpg')

fig = plt.figure(figsize=(24, 15), dpi=160, facecolor='#0b1120')

# -------------------------------------------------------------
# Row 1: Side Profile Photo vs Side Profile CAD vs Isometric View
# -------------------------------------------------------------
ax1 = fig.add_subplot(2, 3, 1)
ax1.imshow(crop_side)
ax1.set_title("1. YOUR PHOTO: Factory Ashtray Side Profile\n(Milwaukee Fastback Scale, 11.14° Tilt, 47.3° Ramp)", color='#38bdf8', fontsize=11, fontweight='bold', pad=10)
ax1.axis('off')

ax2 = fig.add_subplot(2, 3, 2, projection='3d')
poly_side = Poly3DCollection(vecs_ds, facecolors=cols_ds, edgecolors='#1e293b', linewidths=0.2)
ax2.add_collection3d(poly_side)
ax2.set_xlim([-55, 55])
ax2.set_ylim([-15, 145])
ax2.set_zlim([-110, 35])
ax2.view_init(elev=0, azim=0)
ax2.set_facecolor('#0f172a')
ax2.set_title("2. CAD TRUE WEDGE SIDE PROFILE\n(Identical 11.14° Slant, 52mm Floor, 47.3° HVAC Ramp)", color='#4ade80', fontsize=11, fontweight='bold', pad=10)
ax2.axis('off')

ax3 = fig.add_subplot(2, 3, 3, projection='3d')
poly_iso = Poly3DCollection(vecs_ds, facecolors=cols_ds, edgecolors='#1e293b', linewidths=0.2)
ax3.add_collection3d(poly_iso)
ax3.set_xlim([-55, 55])
ax3.set_ylim([-15, 145])
ax3.set_zlim([-110, 35])
ax3.view_init(elev=28, azim=-125)
ax3.set_facecolor('#0f172a')
ax3.set_title("3. CAD 3D ISOMETRIC: +5.15mm Off-Center Plate\n(Driver Wing: 10.35mm | Passenger Wing: 20.65mm)", color='#fbbf24', fontsize=11, fontweight='bold', pad=10)
ax3.axis('off')

# -------------------------------------------------------------
# Row 2: Top View Photo (Measured) vs Top View CAD (Asymmetric) vs Open In Dash Photo
# -------------------------------------------------------------
ax4 = fig.add_subplot(2, 3, 4)
ax4.imshow(crop_top_grid)
ax4.set_title("4. YOUR PHOTO: Measured Asymmetry on OEM Part\n(Driver Overhang: 10.8mm | Passenger Overhang: 21.1mm)", color='#38bdf8', fontsize=11, fontweight='bold', pad=10)
ax4.axis('off')

ax5 = fig.add_subplot(2, 3, 5, projection='3d')
poly_top = Poly3DCollection(vecs_ds, facecolors=cols_ds, edgecolors='#1e293b', linewidths=0.2)
ax5.add_collection3d(poly_top)
ax5.set_xlim([-55, 55])
ax5.set_ylim([-15, 145])
ax5.set_zlim([-110, 35])
# Top-down view looking at faceplate and rails:
ax5.view_init(elev=82, azim=90)
ax5.set_facecolor('#0f172a')
ax5.set_title("5. CAD TOP VIEW: True Asymmetric OEM Offset\n(Plate Shifted +5.15mm Right | Ribs & Body Centered on Rails)", color='#4ade80', fontsize=11, fontweight='bold', pad=10)
ax5.axis('off')

ax6 = fig.add_subplot(2, 3, 6)
# Crop the open drawer area from the dash photo
w_d, h_d = crop_dash_open.size
crop_dash_area = crop_dash_open.crop((200, 1100, w_d - 200, h_d - 800))
ax6.imshow(crop_dash_area)
ax6.set_title("6. YOUR PHOTO: OEM Ashtray Open in Truck Dash\n(Cavity Tracks at Left, Bezel Extends Far to Right)", color='#38bdf8', fontsize=11, fontweight='bold', pad=10)
ax6.axis('off')

fig.suptitle("1:1 Reverse Engineering: 1995 Sonoma Ashtray Off-Center Faceplate Geometry", 
             color='#f8fafc', fontsize=16, fontweight='heavy', y=0.98)

plt.tight_layout(rect=[0.02, 0.02, 0.98, 0.95])
plt.savefig(OUT_IMG, dpi=160, facecolor=fig.get_facecolor(), edgecolor='none')
plt.savefig(ARTIFACT_IMG, dpi=160, facecolor=fig.get_facecolor(), edgecolor='none')
plt.savefig(OFFSET_ANALYSIS_IMG, dpi=160, facecolor=fig.get_facecolor(), edgecolor='none')
print(f"Updated graphic saved to {OUT_IMG}, {ARTIFACT_IMG}, and {OFFSET_ANALYSIS_IMG}")
